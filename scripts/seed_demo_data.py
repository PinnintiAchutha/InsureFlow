"""Local demo data seeder for InsureFlow (100% offline, zero external APIs)."""
import os
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_ENV", "development")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

import django

django.setup()

from django.utils import timezone
from agents.services import register_agent
from authentication.models import User, UserRole
from claims.models import ClaimStatus
from claims.services import submit_claim, update_claim_status
from customers.services import create_customer, verify_customer
from payments.services import record_payment
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products
from renewals.services import scan_upcoming_renewals
from staff.services import create_staff_member


def run():
    seed_default_products()
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "admin@insureflow.local", "AdminPass123!")
    if not User.objects.filter(username="staff1").exists():
        create_staff_member(
            username="staff1",
            email="staff1@insureflow.local",
            password="StaffPass123!",
            first_name="Elena",
            last_name="Vance",
        )
    if not User.objects.filter(username="agent1").exists():
        agent = register_agent(
            username="agent1",
            email="agent1@insureflow.local",
            password="AgentPass123!",
            license_number="IF-LIC-2026-001",
            first_name="Marcus",
            last_name="Sterling",
            territory="Northeast",
            agency_name="Sterling Assurance",
        )
    else:
        agent = User.objects.get(username="agent1").agent_profile

    staff_user = User.objects.get(username="admin")
    products = list(InsuranceProduct.objects.all())
    if products:
        cust = create_customer(
            actor=staff_user,
            full_name="Sophia Mercer",
            email="sophia@example.local",
            phone="555-0142",
            date_of_birth=date(1988, 7, 14),
            city="Boston",
            annual_income=Decimal("95000.00"),
            nominee_name="Liam Mercer",
            nominee_relationship="Spouse",
            assigned_agent=agent,
        )
        verify_customer(cust, status="VERIFIED", verified_by=staff_user)
        pol = create_policy(
            customer=cust,
            product=products[0],
            agent=agent,
            coverage_amount=Decimal("250000.00"),
            duration_months=12,
            start_date=timezone.now().date() - timedelta(days=345),
            actor=staff_user,
        )
        activate_policy(pol, actor=staff_user)
        record_payment(policy=pol, amount=pol.total_premium, recorded_by=staff_user)
        clm = submit_claim(
            policy=pol,
            incident_date=timezone.now().date() - timedelta(days=5),
            description="Initial demo claim record",
            claimed_amount=Decimal("3200.00"),
            submitted_by=staff_user,
        )
        update_claim_status(clm, new_status=ClaimStatus.APPROVED, actor=staff_user, approved_amount=Decimal("3000.00"))
        scan_upcoming_renewals(days_ahead=30)
    print("InsureFlow local demo data seeded successfully.")


if __name__ == "__main__":
    run()
