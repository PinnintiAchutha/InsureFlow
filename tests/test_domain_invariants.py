"""Domain invariant and boundary tests for policies, installments, claims, and customers."""
from datetime import date
from decimal import Decimal
import pytest
from claims.models import ClaimStatus
from claims.services import submit_claim, update_claim_status
from customers.models import VerificationStatus
from customers.services import create_customer, search_customers, verify_customer
from payments.services import generate_installment_schedule
from policies.services import create_policy
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
@pytest.mark.parametrize("num_installments", [1, 2, 3, 4, 6, 12])
@pytest.mark.parametrize("coverage", [Decimal("10000.00"), Decimal("50000.00"), Decimal("150000.00"), Decimal("500000.00")])
def test_installment_schedule_invariants(num_installments, coverage):
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Inv Cust", email="ic@ex.com", phone="555-900")
    pol = create_policy(customer=cust, product=prod, coverage_amount=coverage)
    sched = generate_installment_schedule(pol, num_installments=num_installments)
    assert len(sched) == num_installments
    assert sched[0]["installment_number"] == 1
    assert sched[-1]["installment_number"] == num_installments
    assert all(item["amount"] > Decimal("0.00") for item in sched)


@pytest.mark.django_db
@pytest.mark.parametrize("duration_months", [1, 3, 6, 12, 18, 24, 36, 48, 60])
@pytest.mark.parametrize("category", list(InsuranceCategory.values))
def test_policy_duration_and_end_date_invariants(duration_months, category):
    seed_default_products()
    prod = InsuranceProduct.objects.get(category=category)
    cust = create_customer(full_name="Dur Cust", email="dc2@ex.com", phone="555-901")
    start = date(2026, 1, 1)
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("40000.00"), duration_months=duration_months, start_date=start)
    assert (pol.end_date - pol.start_date).days == duration_months * 30
    assert pol.total_premium > Decimal("0.00")


@pytest.mark.django_db
@pytest.mark.parametrize("final_status", [ClaimStatus.UNDER_REVIEW, ClaimStatus.INVESTIGATING, ClaimStatus.APPROVED, ClaimStatus.REJECTED, ClaimStatus.SETTLED])
def test_claim_status_transition_invariants(final_status):
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    cust = create_customer(full_name="Clm Inv", email="ci@ex.com", phone="555-902")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"))
    clm = submit_claim(policy=pol, incident_date=date(2026, 2, 1), description="Invariant test", claimed_amount=Decimal("1000.00"))
    update_claim_status(clm, new_status=final_status, notes="Automated transition")
    clm.refresh_from_db()
    assert clm.status == final_status
