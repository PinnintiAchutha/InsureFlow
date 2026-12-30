"""Service layer for Local Notification Center."""
from django.utils import timezone
from notifications.models import Notification, NotificationCategory


def send_local_notification(
    *,
    recipient,
    title: str,
    message: str,
    category: str = NotificationCategory.SYSTEM,
    link_url: str = "",
) -> Notification:
    """Create an internal notification record (zero external APIs)."""
    return Notification.objects.create(
        recipient=recipient,
        category=category,
        title=title,
        message=message,
        link_url=link_url,
    )


def mark_notification_read(notification: Notification) -> Notification:
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save(update_fields=["is_read", "read_at", "updated_at"])
    return notification


def mark_all_read(user) -> int:
    return Notification.objects.filter(recipient=user, is_read=False).update(
        is_read=True,
        read_at=timezone.now(),
    )
