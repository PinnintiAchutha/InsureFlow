"""Tests for customer self-service portal services."""
from decimal import Decimal
import pytest
from customers.portal import get_customer_portal_summary, update_customer_nominee
from customers.services import create_customer
from payments.services import record_payment
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_customer_portal_summary_and_nominee_update():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Portal User", email="pu@ex.com", phone="555-404")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    activate_policy(pol)
    record_payment(policy=pol, amount=Decimal("300.00"))

    summary = get_customer_portal_summary(cust)
    assert summary["total_policies"] == 1
    assert summary["active_policies"] == 1
    assert summary["total_paid"] == Decimal("300.00")

    update_customer_nominee(cust, nominee_name="Jane Portal", nominee_relationship="Sister", nominee_phone="555-999")
    cust.refresh_from_db()
    assert cust.nominee_name == "Jane Portal"
