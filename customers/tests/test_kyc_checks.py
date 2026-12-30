"""Tests for customer KYC completeness checker."""
from customers.kyc_checks import check_customer_kyc_completeness
from customers.models import Customer


def test_customer_kyc_completeness():
    c = Customer(full_name="KYC", email="k@ex.com", phone="555")
    res = check_customer_kyc_completeness(c)
    assert res["is_complete"] is False
    assert "address_line1" in res["missing_fields"]
    c.address_line1 = "123 Main St"
    c.nominee_name = "Nominee"
    assert check_customer_kyc_completeness(c)["is_complete"] is True
