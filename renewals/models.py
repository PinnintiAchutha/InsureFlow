"""Policy Renewal Management models for InsureFlow."""
from django.conf import settings
from django.db import models
from core.models import TimeStampedModel
from policies.models import InsurancePolicy


class RenewalStatus(models.TextChoices):
    UPCOMING = "UPCOMING", "Upcoming"
    REMINDER_SENT = "REMINDER_SENT", "Reminder Sent"
    RENEWED = "RENEWED", "Renewed"
    LAPSED = "LAPSED", "Lapsed"
    DECLINED = "DECLINED", "Declined"


class Renewal(TimeStampedModel):
    """Tracks policy renewal windows, reminders, and completed renewals."""

    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="renewals")
    previous_end_date = models.DateField()
    new_start_date = models.DateField()
    new_end_date = models.DateField()
    renewal_premium = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=RenewalStatus.choices,
        default=RenewalStatus.UPCOMING,
        db_index=True,
    )
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    renewed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["previous_end_date"]

    def __str__(self) -> str:
        return f"Renewal {self.policy.policy_number} ({self.status})"
