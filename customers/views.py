"""Web and API views for Customer management."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsAdminOrStaff, IsAgentOrAbove, role_required
from customers.forms import CustomerForm
from customers.models import Customer, VerificationStatus
from customers.serializers import CustomerSerializer
from customers.services import create_customer, search_customers, verify_customer


@role_required("ADMIN", "STAFF", "AGENT")
def customer_list_view(request):
    q = request.GET.get("q", "").strip()
    v_status = request.GET.get("status", "").strip()
    qs = search_customers(query=q, verification_status=v_status, user=request.user)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "customers/list.html",
        {
            "page_obj": page_obj,
            "q": q,
            "selected_status": v_status,
            "statuses": VerificationStatus.choices,
        },
    )


@role_required("ADMIN", "STAFF", "AGENT")
def customer_create_view(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = create_customer(actor=request.user, **form.cleaned_data)
            messages.success(request, f"Customer {customer.customer_number} created.")
            return redirect("customers:detail", pk=customer.pk)
    else:
        form = CustomerForm()
    return render(request, "customers/form.html", {"form": form, "title": "Register Customer"})


@role_required("ADMIN", "STAFF", "AGENT", "CUSTOMER")
def customer_detail_view(request, pk):
    customer = get_object_or_404(Customer.objects.select_related("assigned_agent__user", "user"), pk=pk)
    policies = customer.policies.all() if hasattr(customer, "policies") else []
    documents = customer.documents.all() if hasattr(customer, "documents") else []
    return render(
        request,
        "customers/detail.html",
        {"customer": customer, "policies": policies, "documents": documents},
    )


@role_required("ADMIN", "STAFF", "AGENT")
def customer_edit_view(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer profile updated.")
            return redirect("customers:detail", pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, "customers/form.html", {"form": form, "title": f"Edit {customer.customer_number}"})


@role_required("ADMIN", "STAFF")
def customer_verify_view(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status", VerificationStatus.VERIFIED)
        notes = request.POST.get("notes", "")
        verify_customer(customer, status=new_status, verified_by=request.user, notes=notes)
        messages.success(request, f"Customer verification status updated to {new_status}.")
    return redirect("customers:detail", pk=customer.pk)


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [IsAgentOrAbove]
    filterset_fields = ["verification_status", "city", "assigned_agent"]
    search_fields = ["customer_number", "full_name", "email", "phone"]

    def get_queryset(self):
        return search_customers(user=self.request.user)

    def perform_create(self, serializer):
        customer = create_customer(actor=self.request.user, **serializer.validated_data)
        serializer.instance = customer

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrStaff])
    def verify(self, request, pk=None):
        customer = self.get_object()
        new_status = request.data.get("status", VerificationStatus.VERIFIED)
        notes = request.data.get("notes", "")
        try:
            verify_customer(customer, status=new_status, verified_by=request.user, notes=notes)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CustomerSerializer(customer).data)
