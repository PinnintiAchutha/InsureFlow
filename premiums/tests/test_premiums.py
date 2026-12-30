"""Tests for Local Premium Calculation Engine."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from policies.models import PaymentFrequency
from premiums.services import calculate_premium, compare_product_premiums, get_age_risk_factor
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestPremiumEngine:
    def test_age_risk_factors(self):
        assert get_age_risk_factor(InsuranceCategory.LIFE, 22) == Decimal("1.10")
        assert get_age_risk_factor(InsuranceCategory.LIFE, 35) == Decimal("1.00")
        assert get_age_risk_factor(InsuranceCategory.HEALTH, 55) == Decimal("1.25")
        assert get_age_risk_factor(InsuranceCategory.HEALTH, 68) == Decimal("1.55")
        assert get_age_risk_factor(InsuranceCategory.VEHICLE, 68) == Decimal("1.00")

    def test_calculate_premium_with_multi_year_discount_and_installments(self):
        seed_default_products()
        life_prod = InsuranceProduct.objects.get(category=InsuranceCategory.LIFE)
        calc = calculate_premium(
            product=life_prod,
            coverage_amount=Decimal("200000.00"),
            duration_months=24,
            applicant_age=35,
            installment_frequency=PaymentFrequency.MONTHLY,
        )
        assert calc.discount_percent == Decimal("5.00")
        assert calc.installment_count == 24
        assert calc.total_premium > Decimal("0.00")
        assert "Not an actual insurer-approved quotation" in calc.disclaimer_text

    def test_compare_product_premiums(self):
        seed_default_products()
        prods = InsuranceProduct.objects.all()
        results = compare_product_premiums(products=prods, coverage_amount=Decimal("50000.00"))
        assert len(results) == 6

    def test_calculator_view_and_api(self, client):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        user = User.objects.create_user(username="u_prem", email="up@ex.com", password="Password123!", role=UserRole.CUSTOMER)
        client.force_login(user)
        resp = client.get(reverse("premiums:calculator"))
        assert resp.status_code == 200

        api = APIClient()
        api.force_authenticate(user=user)
        api_resp = api.post(
            "/api/v1/premiums/calculate/",
            {"product_id": prod.pk, "coverage_amount": "100000.00", "duration_months": 12, "applicant_age": 30},
            format="json",
        )
        assert api_resp.status_code == 201
        assert Decimal(api_resp.data["total_premium"]) > 0
