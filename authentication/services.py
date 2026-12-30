"""Authentication and user lifecycle services."""
from django.db import transaction
from audit.models import AuditAction
from audit.services import log_audit_event, log_user_activity
from authentication.models import LocalPasswordResetToken, User, UserProfile, UserRole


@transaction.atomic
def register_user(
    *,
    username: str,
    email: str,
    password: str,
    first_name: str = "",
    last_name: str = "",
    phone_number: str = "",
    role: str = UserRole.CUSTOMER,
    ip_address: str | None = None,
) -> User:
    """Register a new InsureFlow user and create their profile."""
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        role=role,
    )
    UserProfile.objects.get_or_create(user=user)
    log_audit_event(
        actor=user,
        action=AuditAction.CREATE,
        model_name="User",
        object_id=user.pk,
        object_repr=user.username,
        ip_address=ip_address,
        notes=f"Registered user with role {role}",
    )
    log_user_activity(
        user=user,
        activity_type="REGISTER",
        description="Account registered",
        ip_address=ip_address,
    )
    return user


def request_local_password_reset(email: str) -> LocalPasswordResetToken | None:
    """Generate a local password reset token for the matching email (zero external APIs)."""
    user = User.objects.filter(email__iexact=email.strip(), is_active=True).first()
    if not user:
        return None
    token_obj = LocalPasswordResetToken.generate_for_user(user)
    log_audit_event(
        actor=user,
        action=AuditAction.SYSTEM,
        model_name="LocalPasswordResetToken",
        object_id=token_obj.pk,
        object_repr=user.username,
        notes="Local password reset token generated",
    )
    return token_obj


@transaction.atomic
def confirm_local_password_reset(token: str, new_password: str, ip_address: str | None = None) -> bool:
    """Validate local reset token and update password."""
    token_obj = LocalPasswordResetToken.objects.select_related("user").filter(token=token).first()
    if not token_obj or not token_obj.is_valid:
        return False
    user = token_obj.user
    user.set_password(new_password)
    user.save(update_fields=["password"])
    token_obj.is_used = True
    token_obj.save(update_fields=["is_used", "updated_at"])
    log_audit_event(
        actor=user,
        action=AuditAction.UPDATE,
        model_name="User",
        object_id=user.pk,
        object_repr=user.username,
        ip_address=ip_address,
        notes="Password reset completed via local workflow",
    )
    log_user_activity(
        user=user,
        activity_type="PASSWORD_RESET",
        description="Password reset via local token",
        ip_address=ip_address,
    )
    return True
