"""Audit and user activity logging services."""
from typing import Any
from django.utils import timezone
from audit.models import AuditAction, AuditLog, UserActivity


def log_audit_event(
    *,
    actor=None,
    action: str = AuditAction.SYSTEM,
    model_name: str,
    object_id: Any = "",
    object_repr: str = "",
    changes: dict | None = None,
    ip_address: str | None = None,
    notes: str = "",
) -> AuditLog:
    """Record an immutable audit log entry."""
    return AuditLog.objects.create(
        actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
        action=action,
        model_name=model_name,
        object_id=str(object_id) if object_id is not None else "",
        object_repr=object_repr[:255],
        changes=changes or {},
        ip_address=ip_address,
        notes=notes,
    )


def log_user_activity(
    *,
    user,
    activity_type: str,
    description: str,
    ip_address: str | None = None,
    metadata: dict | None = None,
) -> UserActivity | None:
    """Record a user activity event and update last_activity_at."""
    if not user or not getattr(user, "is_authenticated", False):
        return None
    user.last_activity_at = timezone.now()
    user.save(update_fields=["last_activity_at"])
    return UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        description=description[:255],
        ip_address=ip_address,
        metadata=metadata or {},
    )
