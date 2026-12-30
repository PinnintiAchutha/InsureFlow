"""Web and API views for Premium Calculation Engine."""
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from premiums.forms import PremiumCalculatorForm
from premiums.models import PremiumCalculation
from premiums.serializers import PremiumCalculationInputSerializer, PremiumCalculationSerializer
from premiums.services import calculate_premium
from products.models import InsuranceProduct


@login_required
def calculator_view(request):
    result = None
    initial = {}
    if request.GET.get("product"):
        initial["product"] = request.GET.get("product")
    if request.method == "POST":
        form = PremiumCalculatorForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            result = calculate_premium(
                product=cd["product"],
                coverage_amount=cd["coverage_amount"],
                duration_months=cd["duration_months"],
                applicant_age=cd["applicant_age"],
                discount_percent=cd.get("discount_percent") or Decimal("0.00"),
                additional_coverage_amount=cd.get("additional_coverage_amount") or Decimal("0.00"),
                installment_frequency=cd["installment_frequency"],
                calculated_by=request.user,
            )
    else:
        form = PremiumCalculatorForm(initial=initial)
    recent = PremiumCalculation.objects.select_related("product").order_by("-created_at")[:8]
    return render(request, "premiums/calculator.html", {"form": form, "result": result, "recent": recent})


class CalculatePremiumAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PremiumCalculationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        product = get_object_or_404(InsuranceProduct, pk=d["product_id"], is_active=True)
        calc = calculate_premium(
            product=product,
            coverage_amount=d["coverage_amount"],
            duration_months=d["duration_months"],
            applicant_age=d["applicant_age"],
            discount_percent=d["discount_percent"],
            additional_coverage_amount=d["additional_coverage_amount"],
            installment_frequency=d["installment_frequency"],
            calculated_by=request.user,
        )
        return Response(PremiumCalculationSerializer(calc).data, status=status.HTTP_201_CREATED)


class PremiumCalculationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PremiumCalculation.objects.select_related("product").all()
    serializer_class = PremiumCalculationSerializer
    permission_classes = [permissions.IsAuthenticated]
