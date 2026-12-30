"""Audit log CSV exporter and actor activity summary."""
import csv
import io
from django.db.models import Count
from audit.models import AuditLog


def export_audit_logs_csv() -> bytes:
    """Export audit log entries to UTF-8 CSV bytes."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Timestamp", "Actor", "Action", "Model", "Object ID", "IP", "Notes"])
    for log in AuditLog.objects.select_related("actor").all()[:1000]:
        writer.writerow([
            log.created_at.isoformat(),
            log.actor.username if log.actor else "System",
            log.action,
            log.model_name,
            log.object_id,
            log.ip_address or "",
            log.notes,
        ])
    return buf.getvalue().encode("utf-8")


def get_audit_action_breakdown() -> dict:
    """Return audit event counts grouped by action type."""
    rows = AuditLog.objects.values("action").annotate(count=Count("id"))
    return {r["action"]: r["count"] for r in rows}
