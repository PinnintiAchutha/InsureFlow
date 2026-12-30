"""Tests for claim adjuster workload metrics."""
from datetime import date
from decimal import Decimal
import pytest
from authentication.models import User, UserRole
from claims.metrics import get_adjuster_workload
from claims.services import submit_claim
from claims.triage import assign_adjuster
from customers.services import create_customer
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_adjuster_workload_metrics():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    adj = User.objects.create_user(username="adj_m", email="am@ex.com", password="Password123!", role=UserRole.STAFF)
    cust = create_customer(full_name="Work Cust", email="wc@ex.com", phone="555-222")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    clm = submit_claim(policy=pol, incident_date=date.today(), description="Workload", claimed_amount=Decimal("1000.00"))
    assign_adjuster(clm, adjuster=adj)
    wl = get_adjuster_workload()
    assert len(wl) == 1
    assert wl[0]["open_claims"] == 1
