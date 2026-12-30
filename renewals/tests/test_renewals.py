"""Tests for Policy Renewal Management module."""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from customers.services import create_customer
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products
from renewals.models import RenewalStatus
from renewals.services import process_renewal, scan_upcoming_renewals


@pytest.mark.django_db
class TestRenewalsModule:
    def test_scan_and_process_renewal(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="ren_stf", email="rs@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Ren Customer", email="rc@ex.com", phone="555-321")
        # Start 350 days ago with 12 month (360 day) duration -> expires in 10 days
        start = timezone.now().date() - timedelta(days=350)
        pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("80000.00"), duration_months=12, start_date=start)
        activate_policy(pol, actor=staff)

        created = scan_upcoming_renewals(days_ahead=30)
        assert len(created) == 1
        ren = created[0]
        assert ren.status == RenewalStatus.UPCOMING

        process_renewal(ren, actor=staff)
        ren.refresh_from_db()
        pol.refresh_from_db()
        assert ren.status == RenewalStatus.RENEWED
        assert pol.end_date == ren.new_end_date

    def test_renewal_views_and_api(self, client):
        staff = User.objects.create_user(username="ren_v", email="rv@ex.com", password="Password123!", role=UserRole.STAFF)
        client.force_login(staff)
        assert client.get(reverse("renewals:list")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.post("/api/v1/renewals/scan/", {"days_ahead": 30}, format="json").status_code == 200
