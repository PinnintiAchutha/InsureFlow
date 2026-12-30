"""Web and API views for Payments, Refunds, and Commissions."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsAdminOrStaff, role_required
from payments.forms import PaymentRecordForm
from payments.models import Commission, PaymentRecord, RefundRecord
from payments.serializers import CommissionSerializer, PaymentRecordSerializer, RefundRecordSerializer
from payments.services import reconcile_payment, record_payment


@login_required
def payment_list_view(request):
    qs = PaymentRecord.objects.select_related("policy", "customer").all()
    if not (request.user.is_superuser or request.user.role in ("ADMIN", "STAFF")):
        if request.user.role == "AGENT":
            qs = qs.filter(policy__agent__user=request.user)
        else:
            qs = qs.filter(customer__user=request.user)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "payments/list.html", {"page_obj": page_obj})


@role_required("ADMIN", "STAFF", "AGENT")
def payment_create_view(request):
    if request.method == "POST":
        form = PaymentRecordForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            payment = record_payment(
                policy=cd["policy"],
                amount=cd["amount"],
                payment_method=cd["payment_method"],
                installment_number=cd["installment_number"],
                due_date=cd.get("due_date"),
                recorded_by=request.user,
                notes=cd.get("notes", ""),
            )
            messages.success(request, f"Simulated payment {payment.receipt_number} recorded.")
            return redirect("payments:list")
    else:
        form = PaymentRecordForm()
    return render(request, "payments/form.html", {"form": form})


@role_required("ADMIN", "STAFF")
def payment_reconcile_view(request, pk):
    payment = get_object_or_404(PaymentRecord, pk=pk)
    if request.method == "POST":
        reconcile_payment(payment, actor=request.user)
        messages.success(request, f"Payment {payment.receipt_number} reconciled.")
    return redirect("payments:list")


class PaymentRecordViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentRecordSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "reconciled", "payment_method"]
    search_fields = ["receipt_number", "policy__policy_number"]

    def get_queryset(self):
        qs = PaymentRecord.objects.select_related("policy", "customer").all()
        user = self.request.user
        if user.is_superuser or user.role in ("ADMIN", "STAFF"):
            return qs
        if user.role == "AGENT":
            return qs.filter(policy__agent__user=user)
        return qs.filter(customer__user=user)

    def perform_create(self, serializer):
        d = serializer.validated_data
        payment = record_payment(
            policy=d["policy"],
            amount=d["amount"],
            payment_method=d.get("payment_method", "LOCAL_LEDGER"),
            installment_number=d.get("installment_number", 1),
            due_date=d.get("due_date"),
            recorded_by=self.request.user,
            notes=d.get("notes", ""),
        )
        serializer.instance = payment

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def reconcile(self, request, pk=None):
        payment = self.get_object()
        reconcile_payment(payment, actor=request.user)
        return Response(PaymentRecordSerializer(payment).data)


class RefundRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RefundRecord.objects.all()
    serializer_class = RefundRecordSerializer
    permission_classes = [IsAdminOrStaff]


class CommissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Commission.objects.select_related("agent", "policy").all()
    serializer_class = CommissionSerializer
    permission_classes = [permissions.IsAuthenticated]
