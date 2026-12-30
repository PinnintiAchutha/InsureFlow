"""Notification cleanup and category summary utilities."""
from datetime import timedelta
from django.db.models import Count
from django.utils import timezone
from notifications.models import Notification


def purge_old_read_notifications(*, days_old: int = 90) -> int:
    """Delete read notifications older than days_old."""
    cutoff = timezone.now() - timedelta(days=days_old)
    deleted, _ = Notification.objects.filter(is_read=True, read_at__lt=cutoff).delete()
    return deleted


def get_unread_counts_by_category(user) -> dict:
    """Return unread notification counts grouped by category for a user."""
    rows = (
        Notification.objects.filter(recipient=user, is_read=False)
        .values("category")
        .annotate(count=Count("id"))
    )
    return {r["category"]: r["count"] for r in rows}
