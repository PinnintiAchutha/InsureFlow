"""Web and API views for Renewals."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsAdminOrStaff, IsAgentOrAbove, role_required
from renewals.models import Renewal
from renewals.serializers import RenewalSerializer
from renewals.services import process_renewal, scan_upcoming_renewals


@role_required("ADMIN", "STAFF", "AGENT")
def renewal_list_view(request):
    renewals = Renewal.objects.select_related("policy__customer", "policy__product").all()
    return render(request, "renewals/list.html", {"renewals": renewals})


@role_required("ADMIN", "STAFF")
def renewal_scan_view(request):
    if request.method == "POST":
        created = scan_upcoming_renewals(days_ahead=30)
        messages.info(request, f"Scanned upcoming renewals: {len(created)} new renewal(s) queued.")
    return redirect("renewals:list")


@role_required("ADMIN", "STAFF")
def renewal_process_view(request, pk):
    renewal = get_object_or_404(Renewal, pk=pk)
    if request.method == "POST":
        process_renewal(renewal, actor=request.user)
        messages.success(request, f"Policy {renewal.policy.policy_number} renewed.")
    return redirect("renewals:list")


class RenewalViewSet(viewsets.ModelViewSet):
    queryset = Renewal.objects.select_related("policy__customer").all()
    serializer_class = RenewalSerializer
    permission_classes = [IsAgentOrAbove]
    filterset_fields = ["status"]

    @action(detail=False, methods=["post"], permission_classes=[IsAdminOrStaff])
    def scan(self, request):
        days = int(request.data.get("days_ahead", 30))
        created = scan_upcoming_renewals(days_ahead=days)
        return Response({"created_count": len(created)})

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def renew(self, request, pk=None):
        renewal = self.get_object()
        process_renewal(renewal, actor=request.user)
        return Response(RenewalSerializer(renewal).data)
