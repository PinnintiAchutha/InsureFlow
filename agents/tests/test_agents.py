"""Tests for Agent management module."""
from decimal import Decimal
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from agents.models import Agent
from agents.services import get_agent_performance_summary, register_agent
from authentication.models import User, UserRole


@pytest.mark.django_db
class TestAgentModule:
    def test_register_agent_and_performance(self):
        agent = register_agent(
            username="agt_smith",
            email="smith@insureflow.local",
            password="AgentPassword123!",
            license_number="LIC-998877",
            territory="Northeast",
            commission_rate=Decimal("12.50"),
        )
        assert agent.agent_code.startswith("IF-AGT-")
        assert agent.user.role == UserRole.AGENT
        perf = get_agent_performance_summary(agent)
        assert perf["assigned_customers"] == 0
        assert perf["total_commission"] == Decimal("0.00")

    def test_agent_views_and_api(self, client):
        agent = register_agent(
            username="agt_lee",
            email="lee@insureflow.local",
            password="AgentPassword123!",
            license_number="LIC-112233",
            territory="West",
        )
        staff = User.objects.create_user(username="stf_agt", email="s_a@ex.com", password="Password123!", role=UserRole.STAFF)
        client.force_login(staff)
        assert client.get(reverse("agents:list")).status_code == 200
        assert client.get(reverse("agents:detail", args=[agent.pk])).status_code == 200

        api = APIClient()
        api.force_authenticate(user=staff)
        resp = api.get(f"/api/v1/agents/{agent.pk}/performance/")
        assert resp.status_code == 200
        assert resp.data["total_policies"] == 0
