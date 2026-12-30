"""Staff management models for InsureFlow."""
from django.conf import settings
from django.db import models
from core.models import TimeStampedModel


class StaffDepartment(models.TextChoices):
    OPERATIONS = "OPERATIONS", "Operations"
    CLAIMS = "CLAIMS", "Claims Processing"
    UNDERWRITING = "UNDERWRITING", "Underwriting"
    FINANCE = "FINANCE", "Finance & Billing"
    COMPLIANCE = "COMPLIANCE", "Compliance & Audit"
    SUPPORT = "SUPPORT", "Customer Support"


class Staff(TimeStampedModel):
    """Internal staff member profile linked to a User account."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    employee_id = models.CharField(max_length=30, unique=True, db_index=True)
    department = models.CharField(
        max_length=30,
        choices=StaffDepartment.choices,
        default=StaffDepartment.OPERATIONS,
        db_index=True,
    )
    designation = models.CharField(max_length=100, default="Insurance Officer")
    hire_date = models.DateField(null=True, blank=True)
    supervisor = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subordinates",
    )
    is_active_staff = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Staff members"
        ordering = ["employee_id"]

    def __str__(self) -> str:
        return f"{self.employee_id} - {self.user.get_full_name() or self.user.username}"
