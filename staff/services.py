"""Service layer for staff management."""
from django.db import transaction
from audit.models import AuditAction
from audit.services import log_audit_event
from authentication.models import User, UserRole
from core.utils import generate_reference_number
from staff.models import Staff, StaffDepartment


@transaction.atomic
def create_staff_member(
    *,
    username: str,
    email: str,
    password: str,
    first_name: str = "",
    last_name: str = "",
    department: str = StaffDepartment.OPERATIONS,
    designation: str = "Insurance Officer",
    hire_date=None,
    actor=None,
) -> Staff:
    """Create a staff user and corresponding Staff record."""
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=UserRole.STAFF,
        is_verified=True,
    )
    emp_id = generate_reference_number("IF-STF")
    staff = Staff.objects.create(
        user=user,
        employee_id=emp_id,
        department=department,
        designation=designation,
        hire_date=hire_date,
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.CREATE,
        model_name="Staff",
        object_id=staff.pk,
        object_repr=str(staff),
        notes=f"Created staff member in {department}",
    )
    return staff
