"""Tests for Underwriting and Risk Assessment module."""
from datetime import date
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from customers.services import create_customer
from policies.models import PolicyStatus
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products
from underwriting.models import RiskCategory, UnderwritingDecision
from underwriting.services import classify_risk_score, decide_underwriting, evaluate_policy_risk


@pytest.mark.django_db
class TestUnderwritingModule:
    def test_classify_risk_score_tiers(self):
        assert classify_risk_score(10) == RiskCategory.LOW
        assert classify_risk_score(40) == RiskCategory.MODERATE
        assert classify_risk_score(70) == RiskCategory.HIGH
        assert classify_risk_score(90) == RiskCategory.CRITICAL

    def test_evaluate_and_approve_underwriting(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="uw_stf", email="uws@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(
            full_name="Clara Barton",
            email="cb@ex.com",
            phone="555-999",
            date_of_birth=date(1990, 5, 10),
            annual_income=Decimal("100000.00"),
        )
        policy = create_policy(customer=cust, product=prod, coverage_amount=Decimal("200000.00"))
        assessment, record = evaluate_policy_risk(
            policy,
            questionnaire_responses={"high_risk_occupation": False, "pre_existing_conditions": False},
            assessed_by=staff,
        )
        assert assessment.total_risk_score < 25
        assert assessment.risk_category == RiskCategory.LOW
        assert "Not a professional underwriting decision" in assessment.disclaimer

        decide_underwriting(record, decision=UnderwritingDecision.APPROVED, reviewer=staff, decision_notes="Clean profile")
        policy.refresh_from_db()
        assert policy.status == PolicyStatus.ACTIVE

    def test_underwriting_dashboard_and_api(self, client):
        staff = User.objects.create_user(username="uw_v", email="uwv@ex.com", password="Password123!", role=UserRole.STAFF)
        client.force_login(staff)
        assert client.get(reverse("underwriting:dashboard")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/underwriting/").status_code == 200
