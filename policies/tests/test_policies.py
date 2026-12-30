"""Tests for Insurance Policy Management module."""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from customers.services import create_customer
from policies.models import InsurancePolicy, PolicyHistory, PolicyStatus
from policies.services import activate_policy, cancel_policy, create_policy, expire_overdue_policies
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestPoliciesModule:
    def test_create_activate_cancel_policy_lifecycle(self):
        seed_default_products()
        product = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="stf_pol", email="stf_p@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Mark Twain", email="mt@ex.com", phone="555-001")

        policy = create_policy(
            customer=cust,
            product=product,
            coverage_amount=Decimal("100000.00"),
            duration_months=12,
            actor=staff,
        )
        assert policy.policy_number.startswith("IF-POL-")
        assert policy.status == PolicyStatus.DRAFT
        assert policy.total_premium > Decimal("0.00")
        assert PolicyHistory.objects.filter(policy=policy).count() == 1

        activate_policy(policy, actor=staff)
        policy.refresh_from_db()
        assert policy.status == PolicyStatus.ACTIVE

        cancel_policy(policy, reason="Customer request", actor=staff)
        policy.refresh_from_db()
        assert policy.status == PolicyStatus.CANCELLED

        with pytest.raises(ValueError):
            activate_policy(policy, actor=staff)

    def test_expire_overdue_policies(self):
        seed_default_products()
        product = InsuranceProduct.objects.first()
        cust = create_customer(full_name="Jane Eyre", email="je@ex.com", phone="555-002")
        past_start = timezone.now().date() - timedelta(days=400)
        policy = create_policy(customer=cust, product=product, coverage_amount=Decimal("50000.00"), duration_months=12, start_date=past_start)
        activate_policy(policy)
        expired_count = expire_overdue_policies()
        assert expired_count == 1
        policy.refresh_from_db()
        assert policy.status == PolicyStatus.EXPIRED

    def test_policy_views_and_api(self, client):
        seed_default_products()
        product = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="stf_pv", email="spv@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Leo Tolstoy", email="lt@ex.com", phone="555-003")
        policy = create_policy(customer=cust, product=product, coverage_amount=Decimal("75000.00"))
        client.force_login(staff)
        assert client.get(reverse("policies:list")).status_code == 200
        assert client.get(reverse("policies:detail", args=[policy.pk])).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        resp = api.post(f"/api/v1/policies/{policy.pk}/activate/")
        assert resp.status_code == 200
        assert resp.data["status"] == PolicyStatus.ACTIVE
