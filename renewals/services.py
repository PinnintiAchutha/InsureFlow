"""Service layer for Policy Renewals."""
from datetime import timedelta
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from policies.models import InsurancePolicy, PolicyHistory, PolicyStatus
from premiums.services import calculate_premium
from renewals.models import Renewal, RenewalStatus


def scan_upcoming_renewals(*, days_ahead: int = 30) -> list[Renewal]:
    """Identify active policies expiring within days_ahead and create Renewal records if missing."""
    today = timezone.now().date()
    cutoff = today + timedelta(days=days_ahead)
    policies = InsurancePolicy.objects.filter(
        status=PolicyStatus.ACTIVE,
        end_date__gte=today,
        end_date__lte=cutoff,
    ).select_related("product", "customer")

    created = []
    for pol in policies:
        if not Renewal.objects.filter(policy=pol, previous_end_date=pol.end_date).exists():
            calc = calculate_premium(
                product=pol.product,
                coverage_amount=pol.coverage_amount,
                duration_months=pol.duration_months,
                save_record=False,
            )
            new_start = pol.end_date + timedelta(days=1)
            new_end = new_start + timedelta(days=pol.duration_months * 30)
            ren = Renewal.objects.create(
                policy=pol,
                previous_end_date=pol.end_date,
                new_start_date=new_start,
                new_end_date=new_end,
                renewal_premium=calc.total_premium,
                status=RenewalStatus.UPCOMING,
            )
            created.append(ren)
    return created


@transaction.atomic
def process_renewal(renewal: Renewal, *, actor=None, notes: str = "") -> Renewal:
    """Renew the associated InsurancePolicy and update its dates and premium."""
    pol = renewal.policy
    prev_status = pol.status
    pol.start_date = renewal.new_start_date
    pol.end_date = renewal.new_end_date
    pol.total_premium = renewal.renewal_premium
    pol.status = PolicyStatus.ACTIVE
    pol.save(update_fields=["start_date", "end_date", "total_premium", "status", "updated_at"])

    renewal.status = RenewalStatus.RENEWED
    renewal.renewed_at = timezone.now()
    renewal.processed_by = actor
    if notes:
        renewal.notes = notes
    renewal.save()

    PolicyHistory.objects.create(
        policy=pol,
        changed_by=actor,
        previous_status=prev_status,
        new_status=PolicyStatus.ACTIVE,
        change_summary=f"Policy renewed until {renewal.new_end_date} for ${renewal.renewal_premium}.",
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.UPDATE,
        model_name="Renewal",
        object_id=renewal.pk,
        object_repr=str(renewal),
        notes=f"Renewed policy {pol.policy_number}",
    )
    return renewal
