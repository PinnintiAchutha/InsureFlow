"""DRF Serializers for audit app."""
from rest_framework import serializers
from audit.models import AuditLog, UserActivity


class AuditLogSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True, default="System")

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_username",
            "action",
            "model_name",
            "object_id",
            "object_repr",
            "changes",
            "ip_address",
            "notes",
            "created_at",
        ]
        read_only_fields = fields


class UserActivitySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = UserActivity
        fields = ["id", "user", "username", "activity_type", "description", "ip_address", "metadata", "created_at"]
        read_only_fields = fields
