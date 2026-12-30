"""Renewal alert digest builder for staff and agents."""
from renewals.models import Renewal, RenewalStatus


def build_renewal_alert_digest() -> list[dict]:
    """Build a summary list of upcoming/reminded renewals."""
    qs = Renewal.objects.filter(status__in=[RenewalStatus.UPCOMING, RenewalStatus.REMINDER_SENT]).select_related(
        "policy__customer"
    )
    return [
        {
            "policy_number": r.policy.policy_number,
            "customer": r.policy.customer.full_name,
            "previous_end_date": str(r.previous_end_date),
            "renewal_premium": str(r.renewal_premium),
        }
        for r in qs
    ]
