"""Web and API views for Insurance Policies."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsAdminOrStaff, IsAgentOrAbove, role_required
from policies.forms import InsurancePolicyForm, PolicyCoverageForm
from policies.models import InsurancePolicy, PolicyStatus
from policies.serializers import InsurancePolicySerializer
from policies.services import activate_policy, cancel_policy, create_policy, get_policies_for_user


@login_required
def policy_list_view(request):
    q = request.GET.get("q", "").strip()
    p_status = request.GET.get("status", "").strip()
    qs = get_policies_for_user(request.user, query=q, status=p_status)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "policies/list.html",
        {"page_obj": page_obj, "q": q, "selected_status": p_status, "statuses": PolicyStatus.choices},
    )


@role_required("ADMIN", "STAFF", "AGENT")
def policy_create_view(request):
    if request.method == "POST":
        form = InsurancePolicyForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            policy = create_policy(
                customer=cd["customer"],
                product=cd["product"],
                agent=cd.get("agent"),
                coverage_amount=cd["coverage_amount"],
                deductible=cd.get("deductible"),
                duration_months=cd["duration_months"],
                start_date=cd["start_date"],
                payment_frequency=cd["payment_frequency"],
                terms_notes=cd.get("terms_notes", ""),
                actor=request.user,
            )
            messages.success(request, f"Policy {policy.policy_number} created.")
            return redirect("policies:detail", pk=policy.pk)
    else:
        form = InsurancePolicyForm()
    return render(request, "policies/form.html", {"form": form, "title": "Create Insurance Policy"})


@login_required
def policy_detail_view(request, pk):
    policy = get_object_or_404(
        InsurancePolicy.objects.select_related("customer", "product", "agent__user").prefetch_related("coverages", "history"),
        pk=pk,
    )
    cov_form = PolicyCoverageForm()
    return render(request, "policies/detail.html", {"policy": policy, "cov_form": cov_form})


@role_required("ADMIN", "STAFF")
def policy_activate_view(request, pk):
    policy = get_object_or_404(InsurancePolicy, pk=pk)
    if request.method == "POST":
        try:
            activate_policy(policy, actor=request.user)
            messages.success(request, f"Policy {policy.policy_number} activated.")
        except ValueError as exc:
            messages.error(request, str(exc))
    return redirect("policies:detail", pk=policy.pk)


@role_required("ADMIN", "STAFF")
def policy_cancel_view(request, pk):
    policy = get_object_or_404(InsurancePolicy, pk=pk)
    if request.method == "POST":
        reason = request.POST.get("reason", "Cancelled by administrator")
        cancel_policy(policy, reason=reason, actor=request.user)
        messages.warning(request, f"Policy {policy.policy_number} cancelled.")
    return redirect("policies:detail", pk=policy.pk)


class InsurancePolicyViewSet(viewsets.ModelViewSet):
    serializer_class = InsurancePolicySerializer
    permission_classes = [IsAgentOrAbove]
    filterset_fields = ["status", "product", "payment_frequency"]
    search_fields = ["policy_number", "customer__full_name"]

    def get_queryset(self):
        return get_policies_for_user(self.request.user)

    def perform_create(self, serializer):
        d = serializer.validated_data
        policy = create_policy(
            customer=d["customer"],
            product=d["product"],
            agent=d.get("agent"),
            coverage_amount=d["coverage_amount"],
            deductible=d.get("deductible"),
            duration_months=d.get("duration_months", 12),
            start_date=d.get("start_date"),
            payment_frequency=d.get("payment_frequency", "ANNUAL"),
            terms_notes=d.get("terms_notes", ""),
            actor=self.request.user,
        )
        serializer.instance = policy

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def activate(self, request, pk=None):
        policy = self.get_object()
        try:
            activate_policy(policy, actor=request.user)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(InsurancePolicySerializer(policy).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def cancel(self, request, pk=None):
        policy = self.get_object()
        reason = request.data.get("reason", "Cancelled via API")
        cancel_policy(policy, reason=reason, actor=request.user)
        return Response(InsurancePolicySerializer(policy).data)
