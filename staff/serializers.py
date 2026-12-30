"""DRF Serializers for staff management."""
from rest_framework import serializers
from staff.models import Staff


class StaffSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Staff
        fields = [
            "id",
            "user",
            "username",
            "email",
            "full_name",
            "employee_id",
            "department",
            "designation",
            "hire_date",
            "supervisor",
            "is_active_staff",
            "notes",
            "created_at",
        ]
