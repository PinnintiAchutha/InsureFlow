"""DRF Serializers for Agent management."""
from rest_framework import serializers
from agents.models import Agent


class AgentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Agent
        fields = [
            "id",
            "user",
            "username",
            "email",
            "full_name",
            "agent_code",
            "license_number",
            "license_expiry",
            "agency_name",
            "territory",
            "commission_rate",
            "is_active_agent",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "agent_code", "created_at"]
