"""Tests for financial loss ratio, claim severity, and retention metrics."""
from datetime import date
from decimal import Decimal
import pytest
from analytics.ratios import calculate_loss_ratio, get_claim_severity_metrics, get_policy_retention_rate
from claims.models import ClaimStatus
from claims.services import submit_claim, update_claim_status
from customers.services import create_customer
from payments.services import record_payment
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_financial_ratios():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Ratio Cust", email="rc2@ex.com", phone="555-808")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    activate_policy(pol)
    record_payment(policy=pol, amount=Decimal("1000.00"))
    clm = submit_claim(policy=pol, incident_date=date.today(), description="Loss ratio test", claimed_amount=Decimal("250.00"))
    update_claim_status(clm, new_status=ClaimStatus.SETTLED)

    assert calculate_loss_ratio() == 25.0
    sev = get_claim_severity_metrics()
    assert sev["avg_claimed"] == 250.0
    assert get_policy_retention_rate() == 100.0
