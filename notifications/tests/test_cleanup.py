"""Tests for notification cleanup and category summary."""
from datetime import timedelta
import pytest
from django.utils import timezone
from authentication.models import User, UserRole
from notifications.cleanup import get_unread_counts_by_category, purge_old_read_notifications
from notifications.models import NotificationCategory
from notifications.services import mark_notification_read, send_local_notification


@pytest.mark.django_db
def test_notification_cleanup_and_category_counts():
    u = User.objects.create_user(username="nc_u", email="nc@ex.com", password="Password123!", role=UserRole.CUSTOMER)
    n1 = send_local_notification(recipient=u, title="T1", message="M1", category=NotificationCategory.SYSTEM)
    n2 = send_local_notification(recipient=u, title="T2", message="M2", category=NotificationCategory.RENEWAL)
    counts = get_unread_counts_by_category(u)
    assert counts[NotificationCategory.SYSTEM] == 1
    assert counts[NotificationCategory.RENEWAL] == 1

    mark_notification_read(n1)
    n1.read_at = timezone.now() - timedelta(days=100)
    n1.save(update_fields=["read_at"])
    assert purge_old_read_notifications(days_old=90) == 1
