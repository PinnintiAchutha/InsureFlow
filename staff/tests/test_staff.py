"""Tests for staff management module."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from staff.models import Staff, StaffDepartment
from staff.services import create_staff_member


@pytest.mark.django_db
class TestStaffModule:
    def test_create_staff_member_service(self):
        staff = create_staff_member(
            username="stf_jane",
            email="jane@insureflow.local",
            password="StaffPassword123!",
            first_name="Jane",
            last_name="Doe",
            department=StaffDepartment.UNDERWRITING,
            designation="Senior Underwriter",
        )
        assert staff.user.role == UserRole.STAFF
        assert staff.employee_id.startswith("IF-STF-")
        assert Staff.objects.count() == 1

    def test_staff_list_rbac_and_api(self, client):
        cust = User.objects.create_user(username="c_stf", email="c_stf@ex.com", password="Password123!", role=UserRole.CUSTOMER)
        client.force_login(cust)
        assert client.get(reverse("staff:list")).status_code == 403

        admin = User.objects.create_user(username="a_stf", email="a_stf@ex.com", password="Password123!", role=UserRole.ADMIN)
        client.force_login(admin)
        assert client.get(reverse("staff:list")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=admin)
        assert api.get("/api/v1/staff/").status_code == 200
