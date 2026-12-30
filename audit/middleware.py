"""Audit activity middleware for tracking authenticated requests."""
from django.utils.deprecation import MiddlewareMixin


class AuditActivityMiddleware(MiddlewareMixin):
    """Lightweight middleware that attaches client IP to request for audit logging."""

    def process_request(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            request.client_ip = x_forwarded_for.split(",")[0].strip()
        else:
            request.client_ip = request.META.get("REMOTE_ADDR", "127.0.0.1")
