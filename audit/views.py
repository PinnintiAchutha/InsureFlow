"""Web and API views for audit app."""
from django.core.paginator import Paginator
from django.shortcuts import render
from rest_framework import viewsets
from core.permissions import IsAdminOrStaff, role_required
from audit.models import AuditLog, UserActivity
from audit.serializers import AuditLogSerializer, UserActivitySerializer


@role_required("ADMIN", "STAFF")
def audit_log_list_view(request):
    """Display searchable, paginated audit logs."""
    qs = AuditLog.objects.select_related("actor").all()
    q = request.GET.get("q", "").strip()
    action = request.GET.get("action", "").strip()
    if q:
        qs = qs.filter(model_name__icontains=q) | qs.filter(object_repr__icontains=q)
    if action:
        qs = qs.filter(action=action)
    paginator = Paginator(qs, 25)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "audit/audit_list.html",
        {"page_obj": page_obj, "q": q, "selected_action": action},
    )


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminOrStaff]
    filterset_fields = ["action", "model_name"]
    search_fields = ["object_id", "object_repr", "notes"]


class UserActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = UserActivity.objects.select_related("user").all()
    serializer_class = UserActivitySerializer
    permission_classes = [IsAdminOrStaff]
    filterset_fields = ["activity_type", "user"]
    search_fields = ["description", "user__username"]
