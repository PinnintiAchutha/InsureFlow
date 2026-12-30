"""Role-based access control permissions for Django views and DRF APIs."""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission


def role_required(*allowed_roles: str):
    """Decorator restricting view access to users with one of the allowed roles."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or getattr(user, "role", None) in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("You do not have permission to access this resource.")

        return _wrapped_view

    return decorator


class IsAdminOrStaff(BasePermission):
    """DRF permission allowing only Admin or Staff users."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or user.role in ("ADMIN", "STAFF"))
        )


class IsAdminUserRole(BasePermission):
    """DRF permission allowing only Admin users."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user and user.is_authenticated and (user.is_superuser or user.role == "ADMIN")
        )


class IsAgentOrAbove(BasePermission):
    """DRF permission allowing Agent, Staff, or Admin users."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or user.role in ("ADMIN", "STAFF", "AGENT"))
        )


class IsOwnerOrStaff(BasePermission):
    """Object-level permission allowing owners, assigned agents, or staff/admin."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.is_superuser or user.role in ("ADMIN", "STAFF"):
            return True
        if hasattr(obj, "user") and obj.user == user:
            return True
        if hasattr(obj, "customer") and getattr(obj.customer, "user", None) == user:
            return True
        if hasattr(obj, "agent") and getattr(obj.agent, "user", None) == user:
            return True
        return False
