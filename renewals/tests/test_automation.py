"""Tests for renewal automation and management command."""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.core.management import call_command
from django.utils import timezone
from authentication.models import User, UserRole
from customers.services import create_customer
from notifications.models import Notification
from policies.services import activate_policy, create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products
from renewals.automation import run_renewal_automation_cycle


@pytest.mark.django_db
def test_renewal_automation_cycle_and_cli():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    u = User.objects.create_user(username="ren_u1", email="ru1@ex.com", password="Password123!", role=UserRole.CUSTOMER)
    cust = create_customer(user=u, full_name="Ren Auto", email="ru1@ex.com", phone="555-777")
    start = timezone.now().date() - timedelta(days=345)
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("60000.00"), duration_months=12, start_date=start)
    activate_policy(pol)

    res = run_renewal_automation_cycle(days_ahead=30, grace_days=15)
    assert res["scanned_new"] == 1
    assert res["reminders_sent"] == 1
    assert Notification.objects.filter(recipient=u).count() == 1
    call_command("process_renewals")
