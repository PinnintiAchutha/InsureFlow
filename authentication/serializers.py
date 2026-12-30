"""DRF Serializers for authentication and user management."""
from rest_framework import serializers
from authentication.models import User, UserProfile, UserRole


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "department",
            "job_title",
            "bio",
            "address",
            "city",
            "country",
            "receive_local_notifications",
        ]


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone_number",
            "is_verified",
            "preferred_theme",
            "is_active",
            "date_joined",
            "last_activity_at",
            "profile",
        ]
        read_only_fields = ["id", "date_joined", "last_activity_at"]


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(
        choices=[(UserRole.CUSTOMER, "Customer"), (UserRole.AGENT, "Insurance Agent")],
        default=UserRole.CUSTOMER,
    )

    class Meta:
        model = User
        fields = ["username", "email", "password", "first_name", "last_name", "phone_number", "role"]


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8, write_only=True)
