"""Web and API views for Underwriting."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsAdminOrStaff, role_required
from policies.models import InsurancePolicy
from underwriting.models import UnderwritingDecision, UnderwritingRecord
from underwriting.serializers import UnderwritingRecordSerializer
from underwriting.services import decide_underwriting, evaluate_policy_risk


@role_required("ADMIN", "STAFF")
def underwriting_dashboard_view(request):
    records = UnderwritingRecord.objects.select_related("policy__customer", "policy__product", "risk_assessment").all()
    pending_count = records.filter(decision=UnderwritingDecision.PENDING).count()
    approved_count = records.filter(decision=UnderwritingDecision.APPROVED).count()
    rejected_count = records.filter(decision=UnderwritingDecision.REJECTED).count()
    return render(
        request,
        "underwriting/dashboard.html",
        {
            "records": records[:30],
            "pending_count": pending_count,
            "approved_count": approved_count,
            "rejected_count": rejected_count,
        },
    )


@role_required("ADMIN", "STAFF")
def underwriting_decide_view(request, pk):
    record = get_object_or_404(UnderwritingRecord, pk=pk)
    if request.method == "POST":
        decision = request.POST.get("decision", UnderwritingDecision.APPROVED)
        notes = request.POST.get("notes", "")
        decide_underwriting(record, decision=decision, reviewer=request.user, decision_notes=notes)
        messages.success(request, f"Underwriting decision recorded: {decision}")
    return redirect("underwriting:dashboard")


class UnderwritingRecordViewSet(viewsets.ModelViewSet):
    queryset = UnderwritingRecord.objects.select_related("policy", "risk_assessment").all()
    serializer_class = UnderwritingRecordSerializer
    permission_classes = [IsAdminOrStaff]
    filterset_fields = ["decision", "risk_assessment__risk_category"]

    @action(detail=False, methods=["post"])
    def evaluate(self, request):
        policy_id = request.data.get("policy_id")
        policy = get_object_or_404(InsurancePolicy, pk=policy_id)
        q_resp = request.data.get("questionnaire_responses", {})
        _, record = evaluate_policy_risk(policy, questionnaire_responses=q_resp, assessed_by=request.user)
        return Response(UnderwritingRecordSerializer(record).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def decide(self, request, pk=None):
        record = self.get_object()
        decision = request.data.get("decision")
        notes = request.data.get("decision_notes", "")
        try:
            decide_underwriting(record, decision=decision, reviewer=request.user, decision_notes=notes)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(UnderwritingRecordSerializer(record).data)
