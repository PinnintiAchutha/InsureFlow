"""Tests for agent commission payout batching, bonuses, and leaderboard."""
from decimal import Decimal
import pytest
from agents.commissions import calculate_agent_tier_bonus, get_territory_leaderboard, settle_agent_commissions
from agents.services import register_agent
from customers.services import create_customer
from payments.services import record_payment
from policies.services import create_policy
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_agent_commission_settlement_and_bonus():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    agent = register_agent(username="agt_b", email="ab@ex.com", password="Password123!", license_number="LIC-B1", territory="South")
    cust = create_customer(full_name="Comm Cust", email="cc@ex.com", phone="555-202", assigned_agent=agent)
    pol = create_policy(customer=cust, product=prod, coverage_amount=Decimal("100000.00"), agent=agent)
    record_payment(policy=pol, amount=Decimal("500.00"))

    count, total = settle_agent_commissions(agent)
    assert count == 1
    assert total == Decimal("50.00")
    assert calculate_agent_tier_bonus(12, total) == Decimal("5.00")
    assert calculate_agent_tier_bonus(2, total) == Decimal("0.00")
    board = get_territory_leaderboard()
    assert len(board) == 1
