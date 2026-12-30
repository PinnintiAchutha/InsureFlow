"""Comprehensive tests for authentication and user management."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import LocalPasswordResetToken, User, UserProfile, UserRole
from authentication.services import (
    confirm_local_password_reset,
    register_user,
    request_local_password_reset,
)


@pytest.mark.django_db
class TestUserModelsAndServices:
    def test_create_user_and_roles(self):
        user = register_user(
            username="alice_cust",
            email="alice@example.com",
            password="StrongPassword123!",
            role=UserRole.CUSTOMER,
        )
        assert user.is_customer_role is True
        assert user.is_admin_role is False
        assert UserProfile.objects.filter(user=user).exists()

    def test_create_superuser_sets_admin_role(self):
        admin = User.objects.create_superuser(
            username="superadmin",
            email="admin@insureflow.local",
            password="AdminPassword123!",
        )
        assert admin.is_admin_role is True
        assert admin.role == UserRole.ADMIN
        assert admin.is_verified is True

    def test_local_password_reset_workflow(self):
        user = register_user(
            username="bob_agent",
            email="bob@example.com",
            password="OldPassword123!",
            role=UserRole.AGENT,
        )
        token_obj = request_local_password_reset("bob@example.com")
        assert token_obj is not None
        assert token_obj.is_valid is True

        ok = confirm_local_password_reset(token_obj.token, "NewStrongPass456!")
        assert ok is True
        user.refresh_from_db()
        assert user.check_password("NewStrongPass456!") is True

        # Reusing same token fails
        assert confirm_local_password_reset(token_obj.token, "AnotherPass789!") is False

    def test_password_reset_unknown_email_returns_none(self):
        assert request_local_password_reset("nobody@example.com") is None


@pytest.mark.django_db
class TestAuthViewsAndAPI:
    def test_register_login_logout_views(self, client):
        resp = client.post(
            reverse("authentication:register"),
            {
                "username": "charlie",
                "email": "charlie@example.com",
                "first_name": "Charlie",
                "last_name": "Brown",
                "phone_number": "555-0101",
                "role": UserRole.CUSTOMER,
                "password": "ComplexPassword99!",
                "confirm_password": "ComplexPassword99!",
            },
        )
        assert resp.status_code == 302
        assert User.objects.filter(username="charlie").exists()

        resp = client.post(reverse("authentication:logout"))
        assert resp.status_code == 302

        resp = client.post(
            reverse("authentication:login"),
            {"username": "charlie", "password": "ComplexPassword99!"},
        )
        assert resp.status_code == 302

    def test_profile_view_requires_login(self, client):
        resp = client.get(reverse("authentication:profile"))
        assert resp.status_code == 302

    def test_api_register_and_jwt_token(self):
        api = APIClient()
        resp = api.post(
            "/api/v1/auth/register/",
            {
                "username": "api_user",
                "email": "api@example.com",
                "password": "ApiPassword123!",
                "role": UserRole.CUSTOMER,
            },
            format="json",
        )
        assert resp.status_code == 201
        token_resp = api.post(
            "/api/v1/auth/token/",
            {"username": "api_user", "password": "ApiPassword123!"},
            format="json",
        )
        assert token_resp.status_code == 200
        assert "access" in token_resp.data

        api.credentials(HTTP_AUTHORIZATION=f"Bearer {token_resp.data['access']}")
        me_resp = api.get("/api/v1/auth/me/")
        assert me_resp.status_code == 200
        assert me_resp.data["username"] == "api_user"
