"""Optimized query selectors for Staff management."""
from django.db.models import Count, QuerySet
from staff.models import Staff


def get_active_staff_by_department(department: str | None = None) -> QuerySet[Staff]:
    """Return active staff members with user and supervisor preloaded."""
    qs = Staff.objects.filter(is_active_staff=True).select_related("user", "supervisor__user")
    if department:
        qs = qs.filter(department=department)
    return qs


def get_staff_department_counts() -> dict:
    """Return active staff counts grouped by department."""
    rows = Staff.objects.filter(is_active_staff=True).values("department").annotate(count=Count("id"))
    return {r["department"]: r["count"] for r in rows}
