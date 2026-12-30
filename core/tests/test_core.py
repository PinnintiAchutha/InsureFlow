"""Tests for Core landing and role-based dashboards."""
import pytest
from django.urls import reverse
from authentication.models import User, UserRole


@pytest.mark.django_db
class TestCoreViews:
    def test_landing_and_role_dashboards(self, client):
        assert client.get(reverse("core:landing")).status_code == 200
        for role in (UserRole.ADMIN, UserRole.STAFF, UserRole.AGENT, UserRole.CUSTOMER):
            u = User.objects.create_user(
                username=f"dash_{role.lower()}",
                email=f"{role.lower()}@ex.com",
                password="Password123!",
                role=role,
            )
            client.force_login(u)
            resp = client.get(reverse("core:dashboard"))
            assert resp.status_code == 200
