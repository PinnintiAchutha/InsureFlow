"""Web and API views for Administration Dashboard."""
from django.contrib import messages
from django.shortcuts import redirect, render
from rest_framework.response import Response
from rest_framework.views import APIView
from administration.models import SystemConfiguration
from administration.services import create_local_json_backup, get_system_statistics
from audit.models import AuditLog
from authentication.models import User
from core.permissions import IsAdminUserRole, role_required


@role_required("ADMIN", "STAFF")
def admin_dashboard_view(request):
    stats = get_system_statistics()
    recent_users = User.objects.order_by("-date_joined")[:10]
    recent_audits = AuditLog.objects.select_related("actor").order_by("-created_at")[:10]
    configs = SystemConfiguration.objects.all()
    return render(
        request,
        "administration/dashboard.html",
        {
            "stats": stats,
            "recent_users": recent_users,
            "recent_audits": recent_audits,
            "configs": configs,
        },
    )


@role_required("ADMIN")
def trigger_backup_view(request):
    if request.method == "POST":
        path = create_local_json_backup()
        messages.success(request, f"Local backup created: {path.name}")
    return redirect("administration:dashboard")


class SystemStatsAPIView(APIView):
    permission_classes = [IsAdminUserRole]

    def get(self, request):
        return Response(get_system_statistics())
