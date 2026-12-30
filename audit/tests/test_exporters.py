"""Tests for audit log CSV exporter and action breakdown."""
import pytest
from audit.exporters import export_audit_logs_csv, get_audit_action_breakdown
from audit.models import AuditAction
from audit.services import log_audit_event


@pytest.mark.django_db
def test_audit_csv_export_and_breakdown():
    log_audit_event(action=AuditAction.CREATE, model_name="Policy", object_id=1, notes="Test export")
    csv_data = export_audit_logs_csv()
    assert b"Policy" in csv_data
    breakdown = get_audit_action_breakdown()
    assert breakdown[AuditAction.CREATE] == 1
