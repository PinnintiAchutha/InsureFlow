"""Web and API views for Claims Management."""
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from claims.forms import ClaimDocumentForm, ClaimForm
from claims.models import Claim, ClaimStatus
from claims.serializers import ClaimSerializer
from claims.services import get_claims_for_user, submit_claim, update_claim_status
from core.permissions import IsAdminOrStaff, role_required


@login_required
def claim_list_view(request):
    q = request.GET.get("q", "").strip()
    c_status = request.GET.get("status", "").strip()
    qs = get_claims_for_user(request.user, query=q, status=c_status)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "claims/list.html",
        {"page_obj": page_obj, "q": q, "selected_status": c_status, "statuses": ClaimStatus.choices},
    )


@login_required
def claim_create_view(request):
    if request.method == "POST":
        form = ClaimForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                claim = submit_claim(
                    policy=cd["policy"],
                    incident_date=cd["incident_date"],
                    incident_location=cd.get("incident_location", ""),
                    claim_type=cd.get("claim_type", "Standard Claim"),
                    claimed_amount=cd["claimed_amount"],
                    description=cd["description"],
                    submitted_by=request.user,
                )
                messages.success(request, f"Claim {claim.claim_number} submitted.")
                return redirect("claims:detail", pk=claim.pk)
            except ValueError as exc:
                form.add_error("claimed_amount", str(exc))
    else:
        form = ClaimForm()
    return render(request, "claims/form.html", {"form": form, "title": "Submit New Claim"})


@login_required
def claim_detail_view(request, pk):
    claim = get_object_or_404(
        Claim.objects.select_related("policy", "customer").prefetch_related("documents", "history"),
        pk=pk,
    )
    doc_form = ClaimDocumentForm()
    return render(request, "claims/detail.html", {"claim": claim, "doc_form": doc_form})


@role_required("ADMIN", "STAFF")
def claim_transition_view(request, pk):
    claim = get_object_or_404(Claim, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        notes = request.POST.get("notes", "")
        amt_raw = request.POST.get("approved_amount")
        approved_amt = Decimal(amt_raw) if amt_raw else None
        update_claim_status(claim, new_status=new_status, actor=request.user, approved_amount=approved_amt, notes=notes)
        messages.success(request, f"Claim {claim.claim_number} updated to {new_status}.")
    return redirect("claims:detail", pk=claim.pk)


class ClaimViewSet(viewsets.ModelViewSet):
    serializer_class = ClaimSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "policy"]
    search_fields = ["claim_number", "policy__policy_number", "customer__full_name"]

    def get_queryset(self):
        return get_claims_for_user(self.request.user)

    def perform_create(self, serializer):
        d = serializer.validated_data
        claim = submit_claim(
            policy=d["policy"],
            incident_date=d["incident_date"],
            incident_location=d.get("incident_location", ""),
            claim_type=d.get("claim_type", "Standard Claim"),
            claimed_amount=d["claimed_amount"],
            description=d["description"],
            submitted_by=self.request.user,
        )
        serializer.instance = claim

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def transition(self, request, pk=None):
        claim = self.get_object()
        new_status = request.data.get("status")
        notes = request.data.get("notes", "")
        approved_amount = request.data.get("approved_amount")
        try:
            update_claim_status(
                claim,
                new_status=new_status,
                actor=request.user,
                approved_amount=Decimal(str(approved_amount)) if approved_amount else None,
                notes=notes,
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ClaimSerializer(claim).data)
