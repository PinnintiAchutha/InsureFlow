"""Tests for advanced claims triage and adjuster assignment."""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.utils import timezone
from authentication.models import User, UserRole
from claims.triage import assign_adjuster, evaluate_claim_triage
from claims.services import submit_claim
from customers.services import create_customer
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestClaimsTriageAndWorkflow:
    def test_claim_triage_priority_and_adjuster_assignment(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        adjuster = User.objects.create_user(username="adj1", email="adj1@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Triage Cust", email="tc@ex.com", phone="555-333")
        pol = create_policy(
            customer=cust,
            product=prod,
            coverage_amount=Decimal("20000.00"),
            start_date=timezone.now().date() - timedelta(days=5),
        )
        claim = submit_claim(
            policy=pol,
            incident_date=timezone.now().date(),
            description="Major incident",
            claimed_amount=Decimal("15000.00"),
        )
        triage = evaluate_claim_triage(claim)
        assert triage["priority"] == "HIGH"
        assert "HIGH_COVERAGE_RATIO" in triage["flags"]
        assert "EARLY_POLICY_INCIDENT" in triage["flags"]

        assign_adjuster(claim, adjuster=adjuster)
        claim.refresh_from_db()
        assert claim.assigned_adjuster == adjuster
