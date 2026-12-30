"""Tests for audit logging and user activity tracking."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from audit.models import AuditAction, AuditLog, UserActivity
from audit.services import log_audit_event, log_user_activity
from authentication.models import User, UserRole


@pytest.mark.django_db
class TestAuditModule:
    def test_log_audit_event_and_user_activity(self):
        user = User.objects.create_user(
            username="auditor",
            email="auditor@example.com",
            password="Password123!",
            role=UserRole.ADMIN,
        )
        log = log_audit_event(
            actor=user,
            action=AuditAction.CREATE,
            model_name="Policy",
            object_id=42,
            object_repr="IF-POL-001",
            changes={"status": "ACTIVE"},
            ip_address="127.0.0.1",
        )
        assert AuditLog.objects.count() == 1
        assert log.actor == user

        act = log_user_activity(
            user=user,
            activity_type="VIEW_REPORT",
            description="Viewed audit log",
            ip_address="127.0.0.1",
        )
        assert act is not None
        assert UserActivity.objects.count() == 1

    def test_audit_list_rbac(self, client):
        cust = User.objects.create_user(
            username="cust1",
            email="cust1@example.com",
            password="Password123!",
            role=UserRole.CUSTOMER,
        )
        client.force_login(cust)
        resp = client.get(reverse("audit:list"))
        assert resp.status_code == 403

        admin = User.objects.create_user(
            username="admin1",
            email="admin1@example.com",
            password="Password123!",
            role=UserRole.ADMIN,
        )
        client.force_login(admin)
        resp = client.get(reverse("audit:list"))
        assert resp.status_code == 200

    def test_audit_api_requires_admin_or_staff(self):
        cust = User.objects.create_user(
            username="cust2",
            email="cust2@example.com",
            password="Password123!",
            role=UserRole.CUSTOMER,
        )
        api = APIClient()
        api.force_authenticate(user=cust)
        assert api.get("/api/v1/audit/logs/").status_code == 403

        staff = User.objects.create_user(
            username="staff1",
            email="staff1@example.com",
            password="Password123!",
            role=UserRole.STAFF,
        )
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/audit/logs/").status_code == 200
