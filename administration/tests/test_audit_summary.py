"""Tests for daily system activity summary."""
import pytest
from administration.audit_summary import get_recent_24h_activity_summary


@pytest.mark.django_db
def test_recent_24h_activity_summary():
    res = get_recent_24h_activity_summary()
    assert res["audit_events_24h"] >= 0
    assert res["user_activities_24h"] >= 0
