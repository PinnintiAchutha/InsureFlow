"""Context processors for notifications."""


def unread_notifications(request):
    """Inject unread notification count into template context."""
    if not hasattr(request, "user") or not request.user.is_authenticated:
        return {"unread_notification_count": 0, "recent_notifications": []}
    try:
        from notifications.models import Notification

        qs = Notification.objects.filter(recipient=request.user, is_read=False)
        return {
            "unread_notification_count": qs.count(),
            "recent_notifications": list(qs.order_by("-created_at")[:5]),
        }
    except Exception:
        return {"unread_notification_count": 0, "recent_notifications": []}
