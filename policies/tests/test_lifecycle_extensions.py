"""Tests for policy selectors, endorsements, suspension, reinstatement, and CLI command."""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.core.management import call_command
from django.utils import timezone
from authentication.models import User, UserRole
from customers.services import create_customer
from policies.lifecycle import add_policy_coverage, apply_coverage_endorsement, reinstate_policy, suspend_policy
from policies.models import PolicyStatus
from policies.selectors import get_active_policies_optimized, get_expiring_policies_within, get_policy_portfolio_summary
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestPolicyLifecycleExtensions:
    def test_selectors_and_endorsements(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        staff = User.objects.create_user(username="pol_ext", email="pe@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = create_customer(full_name="Endorse Cust", email="ec@ex.com", phone="555-111")
        pol = create_policy(
            customer=cust,
            product=prod,
            coverage_amount=Decimal("100000.00"),
            duration_months=12,
            start_date=timezone.now().date() - timedelta(days=345),
        )
        activate_policy(pol, actor=staff)

        assert get_active_policies_optimized().count() == 1
        assert get_expiring_policies_within(30).count() == 1
        summary = get_policy_portfolio_summary()
        assert summary[PolicyStatus.ACTIVE]["count"] == 1

        apply_coverage_endorsement(pol, coverage_delta=Decimal("50000.00"), reason="Increased limit", actor=staff)
        pol.refresh_from_db()
        assert pol.coverage_amount == Decimal("150000.00")

        cov = add_policy_coverage(pol, coverage_name="Roadside Rider", coverage_limit=Decimal("5000.00"), additional_premium=Decimal("50.00"))
        assert cov.pk is not None

        suspend_policy(pol, reason="Non-payment", actor=staff)
        assert pol.status == PolicyStatus.SUSPENDED
        reinstate_policy(pol, reason="Payment cleared", actor=staff)
        assert pol.status == PolicyStatus.ACTIVE

        call_command("expire_policies")
