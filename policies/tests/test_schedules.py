"""Tests for policy billing schedule generator."""
from decimal import Decimal
import pytest
from customers.services import create_customer
from policies.models import PaymentFrequency
from policies.schedules import build_policy_billing_schedule
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_build_policy_billing_schedule():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Sched Cust", email="sc@ex.com", phone="555-777")
    pol = create_policy(
        customer=cust,
        product=prod,
        coverage_amount=Decimal("60000.00"),
        duration_months=12,
        payment_frequency=PaymentFrequency.QUARTERLY,
    )
    sched = build_policy_billing_schedule(pol)
    assert len(sched) == 4
    assert sched[0]["installment"] == 1
