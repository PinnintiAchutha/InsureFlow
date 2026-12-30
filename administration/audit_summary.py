"""Daily system activity and security event summary."""
from datetime import timedelta
from django.utils import timezone
from audit.models import AuditLog, UserActivity


def get_recent_24h_activity_summary() -> dict:
    """Return count of audit logs and user activities in the past 24 hours."""
    since = timezone.now() - timedelta(hours=24)
    return {
        "audit_events_24h": AuditLog.objects.filter(created_at__gte=since).count(),
        "user_activities_24h": UserActivity.objects.filter(created_at__gte=since).count(),
    }
