"""Tests for Financial & Business Reports Engine."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from customers.services import create_customer
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products
from reports.services import export_csv_bytes, export_excel_bytes, export_pdf_bytes


@pytest.mark.django_db
class TestReportsModule:
    def test_csv_excel_pdf_exports(self, client):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="rep_stf", email="rs@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Report Cust", email="rc@ex.com", phone="555-222")
        create_policy(customer=cust, product=prod, coverage_amount=Decimal("60000.00"))

        csv_bytes = export_csv_bytes("policies")
        assert b"IF-POL-" in csv_bytes

        xlsx_bytes = export_excel_bytes("policies")
        assert len(xlsx_bytes) > 100

        pdf_bytes = export_pdf_bytes("policies")
        assert pdf_bytes.startswith(b"%PDF")

        client.force_login(staff)
        assert client.get(reverse("reports:index")).status_code == 200
        assert client.get(reverse("reports:export", args=["policies", "csv"])).status_code == 200
        assert client.get(reverse("reports:export", args=["policies", "xlsx"])).status_code == 200
        assert client.get(reverse("reports:export", args=["policies", "pdf"])).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/reports/policies/").status_code == 200
