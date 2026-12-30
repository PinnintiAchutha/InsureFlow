"""Service layer for Claims Management."""
from decimal import Decimal
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from claims.models import Claim, ClaimHistory, ClaimStatus
from core.utils import generate_reference_number


@transaction.atomic
def submit_claim(
    *,
    policy,
    incident_date,
    description: str,
    claimed_amount: Decimal,
    incident_location: str = "",
    claim_type: str = "Standard Claim",
    submitted_by=None,
) -> Claim:
    """Register a new insurance claim against a policy."""
    if claimed_amount > policy.coverage_amount:
        raise ValueError("Claimed amount cannot exceed policy coverage limit.")
    claim = Claim.objects.create(
        claim_number=generate_reference_number("IF-CLM"),
        policy=policy,
        customer=policy.customer,
        submitted_by=submitted_by,
        incident_date=incident_date,
        incident_location=incident_location,
        claim_type=claim_type,
        description=description,
        claimed_amount=claimed_amount,
        status=ClaimStatus.SUBMITTED,
    )
    ClaimHistory.objects.create(
        claim=claim,
        changed_by=submitted_by,
        previous_status="",
        new_status=ClaimStatus.SUBMITTED,
        notes="Claim registered.",
    )
    log_audit_event(
        actor=submitted_by,
        action=AuditAction.CREATE,
        model_name="Claim",
        object_id=claim.pk,
        object_repr=claim.claim_number,
        notes=f"Claim submitted for policy {policy.policy_number}",
    )
    return claim


@transaction.atomic
def update_claim_status(
    claim: Claim,
    *,
    new_status: str,
    actor=None,
    approved_amount: Decimal | None = None,
    notes: str = "",
) -> Claim:
    """Transition claim status through verification, investigation, approval, rejection, or settlement."""
    if new_status not in ClaimStatus.values:
        raise ValueError(f"Invalid claim status: {new_status}")
    prev = claim.status
    claim.status = new_status
    if new_status == ClaimStatus.INVESTIGATING and notes:
        claim.investigation_notes = f"{claim.investigation_notes}\n{notes}".strip()
    elif new_status == ClaimStatus.APPROVED:
        claim.approved_amount = approved_amount if approved_amount is not None else claim.claimed_amount
    elif new_status == ClaimStatus.REJECTED:
        claim.rejection_reason = notes or "Rejected after review."
    elif new_status == ClaimStatus.SETTLED:
        if claim.approved_amount <= Decimal("0.00"):
            claim.approved_amount = claim.claimed_amount
        claim.settled_amount = claim.approved_amount
        claim.settled_at = timezone.now()
    claim.save()

    ClaimHistory.objects.create(
        claim=claim,
        changed_by=actor,
        previous_status=prev,
        new_status=new_status,
        notes=notes or f"Transitioned to {new_status}",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.APPROVE if new_status in (ClaimStatus.APPROVED, ClaimStatus.SETTLED) else AuditAction.UPDATE,
        model_name="Claim",
        object_id=claim.pk,
        object_repr=claim.claim_number,
        changes={"status": new_status},
        notes=notes,
    )
    return claim


def get_claims_for_user(user, query: str = "", status: str = ""):
    qs = Claim.objects.select_related("policy", "customer", "assigned_adjuster").all()
    if not (user.is_superuser or user.role in ("ADMIN", "STAFF")):
        if user.role == "AGENT":
            qs = qs.filter(policy__agent__user=user)
        else:
            qs = qs.filter(customer__user=user)
    if query:
        qs = qs.filter(
            Q(claim_number__icontains=query)
            | Q(policy__policy_number__icontains=query)
            | Q(customer__full_name__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    return qs
