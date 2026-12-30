"""Tests for Payment Ledger, Refunds, and Commissions."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from agents.services import register_agent
from authentication.models import User, UserRole
from customers.services import create_customer
from payments.models import Commission, PaymentStatus
from payments.services import (
    generate_installment_schedule,
    get_outstanding_balance,
    process_refund,
    reconcile_payment,
    record_payment,
)
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestPaymentsModule:
    def test_record_payment_commission_refund_and_balance(self):
        seed_default_products()
        prod = InsuranceProduct.objects.first()
        agent = register_agent(username="agt_pay", email="ap@ex.com", password="Password123!", license_number="LIC-P1", commission_rate=Decimal("10.00"))
        cust = create_customer(full_name="Payer One", email="p1@ex.com", phone="555-111", assigned_agent=agent)
        policy = create_policy(customer=cust, product=prod, coverage_amount=Decimal("100000.00"), agent=agent)

        initial_bal = get_outstanding_balance(policy)
        assert initial_bal == policy.total_premium

        pmt = record_payment(policy=policy, amount=Decimal("200.00"))
        assert pmt.receipt_number.startswith("IF-RCP-")
        assert "No real money has been transferred" in pmt.ledger_disclaimer
        assert Commission.objects.filter(agent=agent, policy=policy).count() == 1
        assert Commission.objects.first().commission_amount == Decimal("20.00")

        reconcile_payment(pmt)
        pmt.refresh_from_db()
        assert pmt.reconciled is True
        assert pmt.status == PaymentStatus.RECONCILED

        refund = process_refund(payment=pmt, amount=Decimal("50.00"), reason="Overpayment adjustment")
        assert refund.refund_number.startswith("IF-RFD-")

        schedule = generate_installment_schedule(policy, num_installments=4)
        assert len(schedule) == 4

    def test_payment_views_and_api(self, client):
        staff = User.objects.create_user(username="pay_stf", email="ps@ex.com", password="Password123!", role=UserRole.STAFF)
        client.force_login(staff)
        assert client.get(reverse("payments:list")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/payments/records/").status_code == 200
