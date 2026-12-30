"""Tests for customer billing statement generator."""
from decimal import Decimal
import pytest
from customers.services import create_customer
from payments.services import record_payment
from payments.statements import get_customer_billing_statement
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_customer_billing_statement():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Stmt Cust", email="sc2@ex.com", phone="555-444")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    record_payment(policy=pol, amount=Decimal("150.00"))
    stmt = get_customer_billing_statement(cust)
    assert stmt["payment_count"] == 1
    assert stmt["total_completed"] == Decimal("150.00")
