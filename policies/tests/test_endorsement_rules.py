"""Tests for policy endorsement eligibility rules."""
from decimal import Decimal
import pytest
from customers.services import create_customer
from policies.endorsement_rules import can_endorse_policy, validate_endorsement_delta
from policies.services import activate_policy, cancel_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_endorsement_eligibility_rules():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="End Rule", email="er@ex.com", phone="555-101")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    assert can_endorse_policy(pol) is True
    assert validate_endorsement_delta(pol, Decimal("10000.00")) is True
    activate_policy(pol)
    cancel_policy(pol, reason="Done")
    assert can_endorse_policy(pol) is False
