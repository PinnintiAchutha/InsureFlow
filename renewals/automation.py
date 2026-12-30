"""Renewal automation: reminder notifications, grace period lapse, and decline workflow."""
from datetime import timedelta
from django.utils import timezone
from notifications.models import NotificationCategory
from notifications.services import send_local_notification
from renewals.models import Renewal, RenewalStatus
from renewals.services import scan_upcoming_renewals


def send_renewal_reminders() -> int:
    """Send internal local notifications for upcoming renewals that have not been reminded."""
    upcoming = Renewal.objects.filter(status=RenewalStatus.UPCOMING).select_related("policy__customer__user", "policy__agent__user")
    sent = 0
    for ren in upcoming:
        recipient = ren.policy.customer.user or (ren.policy.agent.user if ren.policy.agent else None)
        if recipient:
            send_local_notification(
                recipient=recipient,
                title=f"Renewal Reminder: {ren.policy.policy_number}",
                message=f"Your policy expires on {ren.previous_end_date}. Estimated renewal: ${ren.renewal_premium}.",
                category=NotificationCategory.RENEWAL,
            )
            ren.status = RenewalStatus.REMINDER_SENT
            ren.reminder_sent_at = timezone.now()
            ren.save(update_fields=["status", "reminder_sent_at", "updated_at"])
            sent += 1
    return sent


def mark_lapsed_renewals(*, grace_days: int = 15) -> int:
    """Mark overdue unrenewed records past grace period as LAPSED."""
    cutoff = timezone.now().date() - timedelta(days=grace_days)
    overdue = Renewal.objects.filter(
        status__in=[RenewalStatus.UPCOMING, RenewalStatus.REMINDER_SENT],
        previous_end_date__lt=cutoff,
    )
    return overdue.update(status=RenewalStatus.LAPSED)


def run_renewal_automation_cycle(days_ahead: int = 30, grace_days: int = 15) -> dict:
    """Run full local renewal scan, reminder dispatch, and lapse check."""
    created = scan_upcoming_renewals(days_ahead=days_ahead)
    reminded = send_renewal_reminders()
    lapsed = mark_lapsed_renewals(grace_days=grace_days)
    return {"scanned_new": len(created), "reminders_sent": reminded, "lapsed": lapsed}
