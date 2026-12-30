"""Local database and storage health check service."""
from pathlib import Path
from django.conf import settings
from django.db import connection


def check_local_system_health() -> dict:
    """Verify local database connectivity and media/backup directory readiness."""
    db_ok = False
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_ok = cursor.fetchone()[0] == 1
    except Exception:
        db_ok = False

    media_root = Path(settings.MEDIA_ROOT)
    backup_dir = Path(getattr(settings, "BACKUP_DIR", settings.BASE_DIR / "backups"))
    return {
        "database_ok": db_ok,
        "database_vendor": connection.vendor,
        "media_root_exists": media_root.exists(),
        "backup_dir_exists": backup_dir.exists(),
        "external_api_keys_required": 0,
    }
