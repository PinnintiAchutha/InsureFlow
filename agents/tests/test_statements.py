"""Tests for agent commission CSV exporter."""
from decimal import Decimal
import pytest
from agents.services import register_agent
from agents.statements import export_agent_commission_csv
from customers.services import create_customer
from payments.services import record_payment
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_export_agent_commission_csv():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    agent = register_agent(username="agt_st", email="ast@ex.com", password="Password123!", license_number="LIC-ST1")
    cust = create_customer(full_name="Agt Stmt", email="as2@ex.com", phone="555-333")
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("50000.00"), agent=agent)
    record_payment(policy=pol, amount=Decimal("200.00"))
    csv_bytes = export_agent_commission_csv(agent)
    assert pol.policy_number.encode() in csv_bytes
