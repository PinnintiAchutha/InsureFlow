"""Customer management models for InsureFlow."""
from decimal import Decimal
from django.conf import settings
from django.db import models
from agents.models import Agent
from core.models import SoftDeleteModel


class VerificationStatus(models.TextChoices):
    PENDING = "PENDING", "Pending Verification"
    VERIFIED = "VERIFIED", "Verified"
    REJECTED = "REJECTED", "Rejected"


class Customer(SoftDeleteModel):
    """Insurance customer profile with contact, address, nominee, and verification tracking."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customer_profile",
    )
    customer_number = models.CharField(max_length=30, unique=True, db_index=True)
    full_name = models.CharField(max_length=200, db_index=True)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=25)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=20,
        choices=[("MALE", "Male"), ("FEMALE", "Female"), ("OTHER", "Other")],
        blank=True,
    )
    national_id_masked = models.CharField(max_length=40, blank=True)
    occupation = models.CharField(max_length=120, blank=True)
    annual_income = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    marital_status = models.CharField(
        max_length=20,
        choices=[("SINGLE", "Single"), ("MARRIED", "Married"), ("DIVORCED", "Divorced"), ("WIDOWED", "Widowed")],
        blank=True,
    )
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True, db_index=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default="United States")
    # Nominee
    nominee_name = models.CharField(max_length=200, blank=True)
    nominee_relationship = models.CharField(max_length=60, blank=True)
    nominee_phone = models.CharField(max_length=25, blank=True)
    nominee_email = models.EmailField(blank=True)
    # Verification & Assignment
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_customers",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    assigned_agent = models.ForeignKey(
        Agent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customers",
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["verification_status", "city"]),
        ]

    def __str__(self) -> str:
        return f"{self.customer_number} - {self.full_name}"
