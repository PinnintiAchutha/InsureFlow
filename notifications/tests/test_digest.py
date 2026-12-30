"""Tests for notification digest builder."""
import pytest
from authentication.models import User, UserRole
from notifications.digest import build_user_notification_digest
from notifications.services import send_local_notification


@pytest.mark.django_db
def test_build_user_notification_digest():
    u = User.objects.create_user(username="dig_u", email="du@ex.com", password="Password123!", role=UserRole.CUSTOMER)
    send_local_notification(recipient=u, title="Alert 1", message="Msg 1")
    digest = build_user_notification_digest(u)
    assert digest["unread_count"] == 1
    assert digest["items"][0]["title"] == "Alert 1"
