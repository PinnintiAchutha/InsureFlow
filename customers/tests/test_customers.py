"""Tests for Customer management module."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from agents.services import register_agent
from authentication.models import User, UserRole
from customers.models import Customer, VerificationStatus
from customers.services import create_customer, search_customers, verify_customer


@pytest.mark.django_db
class TestCustomerModule:
    def test_create_and_verify_customer(self):
        staff = User.objects.create_user(username="stf_c", email="stf_c@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(
            actor=staff,
            full_name="Johnathan Carter",
            email="john@example.com",
            phone="555-1234",
            city="Chicago",
            annual_income=Decimal("85000.00"),
            nominee_name="Mary Carter",
            nominee_relationship="Spouse",
        )
        assert cust.customer_number.startswith("IF-CUS-")
        assert cust.verification_status == VerificationStatus.PENDING

        verify_customer(cust, status=VerificationStatus.VERIFIED, verified_by=staff, notes="ID checked")
        cust.refresh_from_db()
        assert cust.verification_status == VerificationStatus.VERIFIED
        assert cust.verified_by == staff

    def test_customer_search_and_soft_delete(self):
        agent = register_agent(username="agt_c", email="agt_c@ex.com", password="Password123!", license_number="LIC-C1")
        c1 = create_customer(full_name="Alice Walker", email="aw@ex.com", phone="111", city="Boston", assigned_agent=agent)
        c2 = create_customer(full_name="Bob Builder", email="bb@ex.com", phone="222", city="Austin")
        assert search_customers(query="Boston").count() == 1
        assert search_customers(user=agent.user).count() == 1
        c2.soft_delete()
        assert Customer.objects.count() == 1
        assert Customer.all_objects.count() == 2

    def test_customer_views_and_api(self, client):
        staff = User.objects.create_user(username="stf_cv", email="stf_cv@ex.com", password="Password123!", role=UserRole.STAFF)
        c = create_customer(full_name="Eva Green", email="eva@ex.com", phone="333", city="Seattle")
        client.force_login(staff)
        assert client.get(reverse("customers:list")).status_code == 200
        assert client.get(reverse("customers:detail", args=[c.pk])).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        resp = api.post(f"/api/v1/customers/{c.pk}/verify/", {"status": "VERIFIED"}, format="json")
        assert resp.status_code == 200
        assert resp.data["verification_status"] == "VERIFIED"
