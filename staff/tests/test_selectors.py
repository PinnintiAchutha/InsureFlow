"""Tests for staff selectors."""
import pytest
from staff.models import StaffDepartment
from staff.selectors import get_active_staff_by_department, get_staff_department_counts
from staff.services import create_staff_member


@pytest.mark.django_db
def test_staff_selectors():
    create_staff_member(username="stf_sel", email="ss@ex.com", password="Password123!", department=StaffDepartment.CLAIMS)
    assert get_active_staff_by_department(StaffDepartment.CLAIMS).count() == 1
    counts = get_staff_department_counts()
    assert counts[StaffDepartment.CLAIMS] == 1
