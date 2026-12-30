"""InsuranceProduct models for InsureFlow."""
from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from core.models import TimeStampedModel


class InsuranceCategory(models.TextChoices):
    LIFE = "LIFE", "Life Insurance"
    HEALTH = "HEALTH", "Health Insurance"
    VEHICLE = "VEHICLE", "Vehicle Insurance"
    HOME = "HOME", "Home Insurance"
    TRAVEL = "TRAVEL", "Travel Insurance"
    BUSINESS = "BUSINESS", "Business Insurance"


class InsuranceProduct(TimeStampedModel):
    """Configurable insurance product catalog supporting all 6 insurance lines."""

    code = models.CharField(max_length=30, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=InsuranceCategory.choices, db_index=True)
    description = models.TextField()
    base_rate_percent = models.DecimalField(
        max_digits=6,
        decimal_places=3,
        default=Decimal("1.500"),
        validators=[MinValueValidator(Decimal("0.010"))],
        help_text="Annual base premium rate as a percentage of coverage amount.",
    )
    min_coverage = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("10000.00"))
    max_coverage = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("1000000.00"))
    min_duration_months = models.PositiveIntegerField(default=12)
    max_duration_months = models.PositiveIntegerField(default=120)
    min_age = models.PositiveIntegerField(default=18)
    max_age = models.PositiveIntegerField(default=75)
    default_deductible = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("500.00"))
    tax_rate_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("8.00"),
        validators=[MinValueValidator(Decimal("0.00")), MaxValueValidator(Decimal("35.00"))],
    )
    commission_rate_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("10.00"),
    )
    features = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["category", "name"]
        indexes = [
            models.Index(fields=["category", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.code} - {self.name} ({self.get_category_display()})"
