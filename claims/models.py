"""Claims Management models for InsureFlow."""
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from core.models import SoftDeleteModel, TimeStampedModel
from core.utils import validate_file_extension, validate_file_size
from customers.models import Customer
from policies.models import InsurancePolicy


class ClaimStatus(models.TextChoices):
    SUBMITTED = "SUBMITTED", "Submitted"
    UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
    INVESTIGATING = "INVESTIGATING", "Investigating"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    SETTLED = "SETTLED", "Settled"


class Claim(SoftDeleteModel):
    """Insurance claim lifecycle record."""

    claim_number = models.CharField(max_length=35, unique=True, db_index=True)
    policy = models.ForeignKey(InsurancePolicy, on_delete=models.PROTECT, related_name="claims")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="claims")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_claims",
    )
    assigned_adjuster = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_claims",
    )
    incident_date = models.DateField()
    incident_location = models.CharField(max_length=255, blank=True)
    claim_type = models.CharField(max_length=100, default="Standard Claim")
    description = models.TextField()
    claimed_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1.00"))],
    )
    approved_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    settled_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(
        max_length=25,
        choices=ClaimStatus.choices,
        default=ClaimStatus.SUBMITTED,
        db_index=True,
    )
    investigation_notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    settled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "incident_date"]),
        ]

    def __str__(self) -> str:
        return f"{self.claim_number} ({self.get_status_display()})"


class ClaimDocument(TimeStampedModel):
    """Supporting evidence document uploaded for a Claim."""

    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name="documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=150)
    document_type = models.CharField(max_length=60, default="Supporting Evidence")
    file = models.FileField(
        upload_to="claim_documents/",
        validators=[validate_file_extension, validate_file_size],
    )
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.claim.claim_number} - {self.title}"


class ClaimHistory(TimeStampedModel):
    """Immutable claim status transition log."""

    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name="history")
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    previous_status = models.CharField(max_length=25, blank=True)
    new_status = models.CharField(max_length=25)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Claim histories"
        ordering = ["-created_at"]
