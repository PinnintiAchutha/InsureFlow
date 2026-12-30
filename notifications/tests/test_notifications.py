"""Tests for Local Notification Center."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from notifications.models import NotificationCategory
from notifications.services import mark_all_read, send_local_notification


@pytest.mark.django_db
class TestNotificationsModule:
    def test_send_and_mark_notifications(self, client):
        user = User.objects.create_user(username="notif_u", email="nu@ex.com", password="Password123!", role=UserRole.CUSTOMER)
        n1 = send_local_notification(recipient=user, title="Renewal Due", message="Policy expires soon", category=NotificationCategory.RENEWAL)
        n2 = send_local_notification(recipient=user, title="Payment Received", message="Receipt issued", category=NotificationCategory.PAYMENT_DUE)
        assert n1.is_read is False

        client.force_login(user)
        assert client.get(reverse("notifications:list")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=user)
        assert api.post(f"/api/v1/notifications/{n1.pk}/mark_read/").status_code == 200
        assert mark_all_read(user) == 1
