"""Tests for system health check service."""
import pytest
from administration.health import check_local_system_health


@pytest.mark.django_db
def test_system_health_check():
    health = check_local_system_health()
    assert health["database_ok"] is True
    assert health["external_api_keys_required"] == 0
