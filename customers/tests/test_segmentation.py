"""Tests for customer income-tier segmentation."""
from decimal import Decimal
from customers.models import Customer
from customers.segmentation import classify_customer_income_tier


def test_customer_income_segmentation():
    assert classify_customer_income_tier(Customer(annual_income=Decimal("200000.00"))) == "ENTERPRISE_HIGH"
    assert classify_customer_income_tier(Customer(annual_income=Decimal("90000.00"))) == "MID_MARKET"
    assert classify_customer_income_tier(Customer(annual_income=Decimal("40000.00"))) == "STANDARD"
