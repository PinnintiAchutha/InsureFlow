"""Tests for Insurance Analytics module."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from analytics.services import forecast_revenue_linear, get_monthly_revenue_dataframe, get_portfolio_kpis
from authentication.models import User, UserRole
from customers.services import create_customer
from payments.services import record_payment
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestAnalyticsModule:
    def test_portfolio_kpis_and_forecast(self, client):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="ana_stf", email="as@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Ana Cust", email="ac@ex.com", phone="555-000")
        pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
        activate_policy(pol, actor=staff)
        record_payment(policy=pol, amount=Decimal("450.00"))

        kpis = get_portfolio_kpis()
        assert kpis["total_policies"] == 1
        assert kpis["active_policies"] == 1
        assert kpis["revenue_total"] == 450.0

        df = get_monthly_revenue_dataframe()
        assert not df.empty
        forecast = forecast_revenue_linear(months_ahead=3)
        assert len(forecast) == 3

        client.force_login(staff)
        assert client.get(reverse("analytics:dashboard")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/analytics/portfolio/").status_code == 200
