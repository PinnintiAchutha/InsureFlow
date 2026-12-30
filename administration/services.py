"""Service layer for Administration, System Monitoring, and Local Backup."""
import json
from pathlib import Path
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.utils import timezone
from administration.models import SystemConfiguration
from agents.models import Agent
from audit.models import AuditLog, UserActivity
from authentication.models import User
from claims.models import Claim
from customers.models import Customer
from policies.models import InsurancePolicy


def get_system_statistics() -> dict:
    """Gather database and application statistics for the Administration Dashboard."""
    db_vendor = connection.vendor
    return {
        "users_total": User.objects.count(),
        "users_active": User.objects.filter(is_active=True).count(),
        "customers_total": Customer.objects.count(),
        "agents_total": Agent.objects.count(),
        "policies_total": InsurancePolicy.objects.count(),
        "claims_total": Claim.objects.count(),
        "audit_logs_total": AuditLog.objects.count(),
        "activities_total": UserActivity.objects.count(),
        "database_engine": db_vendor,
    }


def create_local_json_backup() -> Path:
    """Dump local database snapshot to BACKUP_DIR as JSON (zero external services)."""
    backup_dir = Path(getattr(settings, "BACKUP_DIR", settings.BASE_DIR / "backups"))
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = timezone.now().strftime("%Y%m%d_%H%M%S")
    out_file = backup_dir / f"insureflow_backup_{ts}.json"
    with out_file.open("w", encoding="utf-8") as fh:
        call_command("dumpdata", exclude=["contenttypes", "auth.permission"], indent=2, stdout=fh)
    return out_file


def set_config(key: str, value: str, *, value_type: str = "STRING", description: str = "", actor=None) -> SystemConfiguration:
    obj, _ = SystemConfiguration.objects.update_or_create(
        key=key,
        defaults={
            "value": str(value),
            "value_type": value_type,
            "description": description,
            "updated_by": actor,
        },
    )
    return obj
