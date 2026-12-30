"""Web and API views for Insurance Products."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import permissions, viewsets
from core.permissions import IsAdminOrStaff, role_required
from products.forms import InsuranceProductForm
from products.models import InsuranceCategory, InsuranceProduct
from products.serializers import InsuranceProductSerializer


@login_required
def product_list_view(request):
    qs = InsuranceProduct.objects.all()
    cat = request.GET.get("category", "").strip()
    if cat:
        qs = qs.filter(category=cat)
    return render(
        request,
        "products/list.html",
        {"products": qs, "categories": InsuranceCategory.choices, "selected_category": cat},
    )


@login_required
def product_detail_view(request, pk):
    product = get_object_or_404(InsuranceProduct, pk=pk)
    return render(request, "products/detail.html", {"product": product})


@role_required("ADMIN", "STAFF")
def product_create_view(request):
    if request.method == "POST":
        form = InsuranceProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product {product.code} created.")
            return redirect("products:detail", pk=product.pk)
    else:
        form = InsuranceProductForm()
    return render(request, "products/form.html", {"form": form, "title": "Create Insurance Product"})


@login_required
def product_compare_view(request):
    ids = request.GET.getlist("ids")
    products = InsuranceProduct.objects.filter(pk__in=ids) if ids else InsuranceProduct.objects.filter(is_active=True)[:4]
    return render(request, "products/compare.html", {"products": products})


class InsuranceProductViewSet(viewsets.ModelViewSet):
    queryset = InsuranceProduct.objects.all()
    serializer_class = InsuranceProductSerializer
    filterset_fields = ["category", "is_active"]
    search_fields = ["code", "name", "description"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsAdminOrStaff()]
