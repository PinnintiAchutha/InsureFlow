"""Tests for agent territory distribution statistics."""
import pytest
from agents.services import register_agent
from agents.territory_stats import get_agent_counts_by_territory


@pytest.mark.django_db
def test_agent_territory_counts():
    register_agent(username="agt_t1", email="at1@ex.com", password="Password123!", license_number="LIC-T1", territory="Midwest")
    counts = get_agent_counts_by_territory()
    assert counts["Midwest"] == 1
