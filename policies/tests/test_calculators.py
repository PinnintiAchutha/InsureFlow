"""Tests for policy pro-rata refund calculator."""
from datetime import date, timedelta
from decimal import Decimal
import pytest
from customers.services import create_customer
from policies.calculators import calculate_prorata_refund
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_prorata_refund_calculation():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Pro Rata", email="pr@ex.com", phone="555-123")
    start = date(2026, 1, 1)
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("100000.00"), duration_months=12, start_date=start)
    mid = start + timedelta(days=180)
    refund = calculate_prorata_refund(pol, as_of_date=mid)
    assert Decimal("0.00") < refund < pol.total_premium
    assert calculate_prorata_refund(pol, as_of_date=pol.end_date + timedelta(days=1)) == Decimal("0.00")
