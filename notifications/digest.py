"""Unread notification summary digest builder."""
from notifications.models import Notification


def build_user_notification_digest(user, limit: int = 10) -> dict:
    """Return unread count and latest unread notification titles for a user."""
    qs = Notification.objects.filter(recipient=user, is_read=False).order_by("-created_at")
    return {
        "unread_count": qs.count(),
        "items": list(qs.values("id", "category", "title", "created_at")[:limit]),
    }
