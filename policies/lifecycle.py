"""Policy endorsement, suspension, and reinstatement services."""
from decimal import Decimal
from django.db import transaction
from audit.models import AuditAction
from audit.services import log_audit_event
from policies.models import InsurancePolicy, PolicyCoverage, PolicyHistory, PolicyStatus


@transaction.atomic
def apply_coverage_endorsement(
    policy: InsurancePolicy,
    *,
    coverage_delta: Decimal,
    reason: str,
    actor=None,
) -> InsurancePolicy:
    """Adjust policy coverage amount and recalculate proportional premium."""
    if policy.status in (PolicyStatus.CANCELLED, PolicyStatus.EXPIRED):
        raise ValueError("Cannot endorse a cancelled or expired policy.")
    new_coverage = policy.coverage_amount + coverage_delta
    if new_coverage < Decimal("100.00"):
        raise ValueError("Resulting coverage amount must be at least $100.00.")

    ratio = new_coverage / policy.coverage_amount
    policy.coverage_amount = new_coverage
    policy.premium_amount = (policy.premium_amount * ratio).quantize(Decimal("0.01"))
    policy.tax_amount = (policy.premium_amount * (policy.product.tax_rate_percent / Decimal("100"))).quantize(Decimal("0.01"))
    policy.total_premium = policy.premium_amount + policy.tax_amount
    policy.save(update_fields=["coverage_amount", "premium_amount", "tax_amount", "total_premium", "updated_at"])

    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status=policy.status,
        new_status=policy.status,
        change_summary=f"Endorsement ({coverage_delta:+}): {reason}",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.UPDATE,
        model_name="InsurancePolicy",
        object_id=policy.pk,
        object_repr=policy.policy_number,
        changes={"coverage_amount": str(new_coverage), "reason": reason},
    )
    return policy


@transaction.atomic
def suspend_policy(policy: InsurancePolicy, *, reason: str, actor=None) -> InsurancePolicy:
    """Temporarily suspend an active policy."""
    if policy.status != PolicyStatus.ACTIVE:
        raise ValueError("Only active policies can be suspended.")
    policy.status = PolicyStatus.SUSPENDED
    policy.save(update_fields=["status", "updated_at"])
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status=PolicyStatus.ACTIVE,
        new_status=PolicyStatus.SUSPENDED,
        change_summary=f"Policy suspended: {reason}",
    )
    return policy


@transaction.atomic
def reinstate_policy(policy: InsurancePolicy, *, reason: str = "Reinstated", actor=None) -> InsurancePolicy:
    """Reinstate a suspended policy back to ACTIVE."""
    if policy.status != PolicyStatus.SUSPENDED:
        raise ValueError("Only suspended policies can be reinstated.")
    policy.status = PolicyStatus.ACTIVE
    policy.save(update_fields=["status", "updated_at"])
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status=PolicyStatus.SUSPENDED,
        new_status=PolicyStatus.ACTIVE,
        change_summary=f"Policy reinstated: {reason}",
    )
    return policy


@transaction.atomic
def add_policy_coverage(
    policy: InsurancePolicy,
    *,
    coverage_name: str,
    coverage_limit: Decimal,
    additional_premium: Decimal = Decimal("0.00"),
    description: str = "",
) -> PolicyCoverage:
    """Attach a new coverage rider to an existing policy and update total premium."""
    cov = PolicyCoverage.objects.create(
        policy=policy,
        coverage_name=coverage_name,
        coverage_limit=coverage_limit,
        additional_premium=additional_premium,
        description=description,
    )
    if additional_premium > Decimal("0.00"):
        policy.premium_amount += additional_premium
        policy.total_premium += additional_premium
        policy.save(update_fields=["premium_amount", "total_premium", "updated_at"])
    return cov
