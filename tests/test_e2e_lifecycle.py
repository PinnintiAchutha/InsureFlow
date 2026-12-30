"""End-to-end lifecycle integration tests across all InsureFlow modules."""
from datetime import date, timedelta
from decimal import Decimal
import pytest
from django.utils import timezone
from agents.services import get_agent_performance_summary, register_agent
from analytics.services import get_portfolio_kpis
from authentication.models import User, UserRole
from claims.models import ClaimStatus
from claims.services import submit_claim, update_claim_status
from customers.models import VerificationStatus
from customers.services import create_customer, verify_customer
from notifications.models import NotificationCategory
from notifications.services import send_local_notification
from payments.models import Commission
from payments.services import get_outstanding_balance, process_refund, reconcile_payment, record_payment
from policies.models import PolicyStatus
from policies.services import create_policy
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products
from renewals.models import RenewalStatus
from renewals.services import process_renewal, scan_upcoming_renewals
from underwriting.models import UnderwritingDecision
from underwriting.services import decide_underwriting, evaluate_policy_risk


@pytest.mark.django_db
@pytest.mark.parametrize("category", list(InsuranceCategory.values))
@pytest.mark.parametrize("coverage", [Decimal("25000.00"), Decimal("100000.00"), Decimal("250000.00")])
@pytest.mark.parametrize("duration", [12, 24])
def test_full_insurance_lifecycle_all_categories(category, coverage, duration):
    """Verify customer -> policy -> underwriting -> payment -> commission -> claim -> renewal -> analytics."""
    seed_default_products()
    product = InsuranceProduct.objects.get(category=category)
    staff = User.objects.create_user(
        username=f"stf_{category}_{coverage}_{duration}",
        email=f"stf_{category}_{coverage}_{duration}@ex.com",
        password="Password123!",
        role=UserRole.STAFF,
    )
    agent = register_agent(
        username=f"agt_{category}_{coverage}_{duration}",
        email=f"agt_{category}_{coverage}_{duration}@ex.com",
        password="Password123!",
        license_number=f"LIC-{category}-{int(coverage)}-{duration}",
        commission_rate=Decimal("10.00"),
    )
    cust = create_customer(
        actor=staff,
        full_name=f"Customer {category}",
        email=f"c_{category}_{int(coverage)}_{duration}@ex.com",
        phone="555-0100",
        date_of_birth=date(1988, 3, 15),
        annual_income=Decimal("120000.00"),
        assigned_agent=agent,
    )
    verify_customer(cust, status=VerificationStatus.VERIFIED, verified_by=staff)

    start_dt = timezone.now().date() - timedelta(days=duration * 30 - 10)
    policy = create_policy(
        customer=cust,
        product=product,
        agent=agent,
        coverage_amount=coverage,
        duration_months=duration,
        start_date=start_dt,
        actor=staff,
    )
    assessment, uw_record = evaluate_policy_risk(policy, assessed_by=staff)
    assert assessment.total_risk_score >= 0
    decide_underwriting(uw_record, decision=UnderwritingDecision.APPROVED, reviewer=staff)
    policy.refresh_from_db()
    assert policy.status == PolicyStatus.ACTIVE

    pmt = record_payment(policy=policy, amount=policy.total_premium, recorded_by=staff)
    reconcile_payment(pmt, actor=staff)
    assert get_outstanding_balance(policy) == Decimal("0.00")
    assert Commission.objects.filter(agent=agent, policy=policy).exists()

    claim = submit_claim(
        policy=policy,
        incident_date=timezone.now().date(),
        description=f"Test claim for {category}",
        claimed_amount=Decimal("1500.00"),
        submitted_by=staff,
    )
    update_claim_status(claim, new_status=ClaimStatus.APPROVED, actor=staff, approved_amount=Decimal("1200.00"))
    update_claim_status(claim, new_status=ClaimStatus.SETTLED, actor=staff)
    claim.refresh_from_db()
    assert claim.status == ClaimStatus.SETTLED

    renewals = scan_upcoming_renewals(days_ahead=30)
    assert len(renewals) >= 1
    process_renewal(renewals[0], actor=staff)
    renewals[0].refresh_from_db()
    assert renewals[0].status == RenewalStatus.RENEWED

    notif = send_local_notification(
        recipient=staff,
        title="Lifecycle Complete",
        message=policy.policy_number,
        category=NotificationCategory.SYSTEM,
    )
    assert notif.pk is not None
    perf = get_agent_performance_summary(agent)
    assert perf["total_policies"] >= 1
    kpis = get_portfolio_kpis()
    assert kpis["total_policies"] >= 1
