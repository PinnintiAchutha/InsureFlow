"""DRF Serializers for Notifications."""
from rest_framework import serializers
from notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "category", "title", "message", "link_url", "is_read", "read_at", "created_at"]
        read_only_fields = ["id", "created_at"]
