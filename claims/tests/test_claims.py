"""Tests for Claims Management module."""
from datetime import date
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from claims.models import ClaimStatus
from claims.services import submit_claim, update_claim_status
from customers.services import create_customer
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestClaimsModule:
    def test_claim_submission_validation_and_settlement(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="clm_stf", email="cs@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Claimant One", email="c1@ex.com", phone="555-777")
        policy = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
        activate_policy(policy, actor=staff)

        with pytest.raises(ValueError):
            submit_claim(policy=policy, incident_date=date.today(), description="Too high", claimed_amount=Decimal("60000.00"))

        claim = submit_claim(
            policy=policy,
            incident_date=date.today(),
            description="Minor collision",
            claimed_amount=Decimal("4500.00"),
            submitted_by=staff,
        )
        assert claim.claim_number.startswith("IF-CLM-")
        assert claim.status == ClaimStatus.SUBMITTED

        update_claim_status(claim, new_status=ClaimStatus.INVESTIGATING, actor=staff, notes="Inspecting report")
        update_claim_status(claim, new_status=ClaimStatus.APPROVED, actor=staff, approved_amount=Decimal("4000.00"))
        update_claim_status(claim, new_status=ClaimStatus.SETTLED, actor=staff)
        claim.refresh_from_db()
        assert claim.status == ClaimStatus.SETTLED
        assert claim.settled_amount == Decimal("4000.00")

    def test_claim_views_and_api(self, client):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="clm_v", email="cv@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Claimant Two", email="c2@ex.com", phone="555-888")
        policy = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
        claim = submit_claim(policy=policy, incident_date=date.today(), description="Water damage", claimed_amount=Decimal("2500.00"))

        client.force_login(staff)
        assert client.get(reverse("claims:list")).status_code == 200
        assert client.get(reverse("claims:detail", args=[claim.pk])).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        resp = api.post(f"/api/v1/claims/{claim.pk}/transition/", {"status": ClaimStatus.APPROVED, "approved_amount": "2000.00"}, format="json")
        assert resp.status_code == 200
        assert resp.data["status"] == ClaimStatus.APPROVED
