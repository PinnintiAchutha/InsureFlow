"""Insurance Policy, Coverage, and Policy History models."""
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from agents.models import Agent
from core.models import SoftDeleteModel, TimeStampedModel
from customers.models import Customer
from products.models import InsuranceProduct


class PolicyStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    PENDING_UNDERWRITING = "PENDING_UNDERWRITING", "Pending Underwriting"
    ACTIVE = "ACTIVE", "Active"
    EXPIRED = "EXPIRED", "Expired"
    CANCELLED = "CANCELLED", "Cancelled"
    SUSPENDED = "SUSPENDED", "Suspended"


class PaymentFrequency(models.TextChoices):
    MONTHLY = "MONTHLY", "Monthly"
    QUARTERLY = "QUARTERLY", "Quarterly"
    SEMI_ANNUAL = "SEMI_ANNUAL", "Semi-Annual"
    ANNUAL = "ANNUAL", "Annual"


class InsurancePolicy(SoftDeleteModel):
    """Core insurance policy entity tracking lifecycle, coverage, and financials."""

    policy_number = models.CharField(max_length=35, unique=True, db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="policies")
    product = models.ForeignKey(InsuranceProduct, on_delete=models.PROTECT, related_name="policies")
    agent = models.ForeignKey(
        Agent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="policies",
    )
    status = models.CharField(
        max_length=30,
        choices=PolicyStatus.choices,
        default=PolicyStatus.DRAFT,
        db_index=True,
    )
    coverage_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("100.00"))],
    )
    deductible = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("500.00"))
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_premium = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    payment_frequency = models.CharField(
        max_length=20,
        choices=PaymentFrequency.choices,
        default=PaymentFrequency.ANNUAL,
    )
    duration_months = models.PositiveIntegerField(default=12)
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(db_index=True)
    activated_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    terms_notes = models.TextField(blank=True)
    line_specific_details = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name_plural = "Insurance policies"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "end_date"]),
            models.Index(fields=["customer", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.policy_number} ({self.get_status_display()})"


class PolicyCoverage(TimeStampedModel):
    """Individual coverage items and riders attached to an InsurancePolicy."""

    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="coverages")
    coverage_name = models.CharField(max_length=150)
    coverage_limit = models.DecimalField(max_digits=14, decimal_places=2)
    additional_premium = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    description = models.TextField(blank=True)
    is_included = models.BooleanField(default=True)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.policy.policy_number} - {self.coverage_name}"


class PolicyHistory(TimeStampedModel):
    """Immutable status and lifecycle history for an InsurancePolicy."""

    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="history")
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    change_summary = models.TextField()

    class Meta:
        verbose_name_plural = "Policy histories"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.policy.policy_number}: {self.previous_status} -> {self.new_status}"
