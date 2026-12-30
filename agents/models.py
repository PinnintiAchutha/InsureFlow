"""Agent management models for InsureFlow."""
from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from core.models import TimeStampedModel


class Agent(TimeStampedModel):
    """Insurance agent profile with licensing, territory, and commission configuration."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="agent_profile",
    )
    agent_code = models.CharField(max_length=30, unique=True, db_index=True)
    license_number = models.CharField(max_length=50, unique=True)
    license_expiry = models.DateField(null=True, blank=True)
    agency_name = models.CharField(max_length=150, blank=True)
    territory = models.CharField(max_length=100, blank=True, db_index=True)
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("10.00"),
        validators=[MinValueValidator(Decimal("0.00")), MaxValueValidator(Decimal("50.00"))],
        help_text="Default commission percentage on sold policies.",
    )
    is_active_agent = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["agent_code"]
        indexes = [
            models.Index(fields=["territory", "is_active_agent"]),
        ]

    def __str__(self) -> str:
        return f"{self.agent_code} - {self.user.get_full_name() or self.user.username}"
