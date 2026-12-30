"""Tests for duplicate-incident claim screening."""
from datetime import date
from decimal import Decimal
import pytest
from claims.fraud_rules import has_duplicate_incident_date
from claims.services import submit_claim
from customers.services import create_customer
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_duplicate_incident_date_detection():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Dup Clm", email="dc@ex.com", phone="555-202")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    c1 = submit_claim(policy=pol, incident_date=date(2026, 3, 1), description="First", claimed_amount=Decimal("500.00"))
    assert has_duplicate_incident_date(c1) is False
    c2 = submit_claim(policy=pol, incident_date=date(2026, 3, 1), description="Second", claimed_amount=Decimal("600.00"))
    assert has_duplicate_incident_date(c2) is True
