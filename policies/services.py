"""Service layer for Insurance Policy lifecycle management."""
from datetime import date, timedelta
from decimal import Decimal
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from core.utils import generate_reference_number
from policies.models import InsurancePolicy, PolicyCoverage, PolicyHistory, PolicyStatus


def _compute_initial_premium(product, coverage_amount: Decimal, duration_months: int) -> tuple[Decimal, Decimal, Decimal]:
    """Compute base premium, tax, and total from product configuration."""
    annual_rate = product.base_rate_percent / Decimal("100")
    duration_factor = Decimal(duration_months) / Decimal("12")
    base_premium = (coverage_amount * annual_rate * duration_factor).quantize(Decimal("0.01"))
    tax = (base_premium * (product.tax_rate_percent / Decimal("100"))).quantize(Decimal("0.01"))
    return base_premium, tax, base_premium + tax


@transaction.atomic
def create_policy(
    *,
    customer,
    product,
    coverage_amount: Decimal,
    duration_months: int = 12,
    start_date: date | None = None,
    agent=None,
    deductible: Decimal | None = None,
    payment_frequency: str = "ANNUAL",
    terms_notes: str = "",
    line_specific_details: dict | None = None,
    actor=None,
) -> InsurancePolicy:
    """Create a new insurance policy in DRAFT status with computed premium."""
    start = start_date or timezone.now().date()
    end = start + timedelta(days=duration_months * 30)
    base_prem, tax_amt, total_prem = _compute_initial_premium(product, coverage_amount, duration_months)

    policy = InsurancePolicy.objects.create(
        policy_number=generate_reference_number("IF-POL"),
        customer=customer,
        product=product,
        agent=agent or customer.assigned_agent,
        status=PolicyStatus.DRAFT,
        coverage_amount=coverage_amount,
        deductible=deductible if deductible is not None else product.default_deductible,
        premium_amount=base_prem,
        tax_amount=tax_amt,
        total_premium=total_prem,
        payment_frequency=payment_frequency,
        duration_months=duration_months,
        start_date=start,
        end_date=end,
        terms_notes=terms_notes,
        line_specific_details=line_specific_details or {},
    )
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status="",
        new_status=PolicyStatus.DRAFT,
        change_summary="Policy created in DRAFT status.",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.CREATE,
        model_name="InsurancePolicy",
        object_id=policy.pk,
        object_repr=policy.policy_number,
        notes=f"Created {product.category} policy for {customer.full_name}",
    )
    return policy


@transaction.atomic
def activate_policy(policy: InsurancePolicy, *, actor=None, notes: str = "") -> InsurancePolicy:
    """Transition a policy to ACTIVE status."""
    prev = policy.status
    if prev == PolicyStatus.CANCELLED:
        raise ValueError("Cannot activate a cancelled policy.")
    policy.status = PolicyStatus.ACTIVE
    policy.activated_at = timezone.now()
    policy.save(update_fields=["status", "activated_at", "updated_at"])
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status=prev,
        new_status=PolicyStatus.ACTIVE,
        change_summary=notes or "Policy activated.",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.APPROVE,
        model_name="InsurancePolicy",
        object_id=policy.pk,
        object_repr=policy.policy_number,
        changes={"status": PolicyStatus.ACTIVE},
    )
    return policy


@transaction.atomic
def cancel_policy(policy: InsurancePolicy, *, reason: str, actor=None) -> InsurancePolicy:
    """Cancel an insurance policy with reason tracking."""
    prev = policy.status
    policy.status = PolicyStatus.CANCELLED
    policy.cancelled_at = timezone.now()
    policy.cancellation_reason = reason
    policy.save(update_fields=["status", "cancelled_at", "cancellation_reason", "updated_at"])
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=actor,
        previous_status=prev,
        new_status=PolicyStatus.CANCELLED,
        change_summary=f"Cancelled: {reason}",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.UPDATE,
        model_name="InsurancePolicy",
        object_id=policy.pk,
        object_repr=policy.policy_number,
        changes={"status": PolicyStatus.CANCELLED, "reason": reason},
    )
    return policy


def expire_overdue_policies(*, as_of_date: date | None = None) -> int:
    """Mark active policies past their end_date as EXPIRED."""
    today = as_of_date or timezone.now().date()
    overdue = InsurancePolicy.objects.filter(status=PolicyStatus.ACTIVE, end_date__lt=today)
    count = 0
    for pol in overdue:
        pol.status = PolicyStatus.EXPIRED
        pol.save(update_fields=["status", "updated_at"])
        PolicyHistory.objects.create(
            policy=pol,
            previous_status=PolicyStatus.ACTIVE,
            new_status=PolicyStatus.EXPIRED,
            change_summary=f"Automatically expired as of {today}.",
        )
        count += 1
    return count


def get_policies_for_user(user, query: str = "", status: str = ""):
    """Return role-scoped policies queryset."""
    qs = InsurancePolicy.objects.select_related("customer", "product", "agent__user").all()
    if not (user.is_superuser or user.role in ("ADMIN", "STAFF")):
        if user.role == "AGENT":
            qs = qs.filter(agent__user=user)
        else:
            qs = qs.filter(customer__user=user)
    if query:
        qs = qs.filter(
            Q(policy_number__icontains=query)
            | Q(customer__full_name__icontains=query)
            | Q(product__name__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    return qs
