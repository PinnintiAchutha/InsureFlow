"""Tests for Administration module."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from administration.services import create_local_json_backup, get_system_statistics, set_config
from authentication.models import User, UserRole


@pytest.mark.django_db
class TestAdministrationModule:
    def test_system_stats_config_and_backup(self, settings, tmp_path, client):
        settings.BACKUP_DIR = tmp_path
        admin = User.objects.create_user(username="sys_adm", email="sa@ex.com", password="Password123!", role=UserRole.ADMIN)
        cfg = set_config("MAX_CLAIM_AUTO_REVIEW", "5000", value_type="INT", actor=admin)
        assert cfg.key == "MAX_CLAIM_AUTO_REVIEW"

        stats = get_system_statistics()
        assert stats["users_total"] >= 1
        assert stats["database_engine"] == "sqlite"

        backup_path = create_local_json_backup()
        assert backup_path.exists()

        client.force_login(admin)
        assert client.get(reverse("administration:dashboard")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=admin)
        assert api.get("/api/v1/administration/stats/").status_code == 200
