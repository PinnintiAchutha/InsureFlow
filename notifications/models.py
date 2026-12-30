"""Local Notification models for InsureFlow (zero external APIs)."""
from django.conf import settings
from django.db import models
from core.models import TimeStampedModel


class NotificationCategory(models.TextChoices):
    EXPIRATION = "EXPIRATION", "Policy Expiration"
    PAYMENT_DUE = "PAYMENT_DUE", "Premium Due"
    CLAIM_STATUS = "CLAIM_STATUS", "Claim Status"
    RENEWAL = "RENEWAL", "Policy Renewal"
    SYSTEM = "SYSTEM", "System Alert"


class Notification(TimeStampedModel):
    """Internal local notification center entry."""

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    category = models.CharField(
        max_length=25,
        choices=NotificationCategory.choices,
        default=NotificationCategory.SYSTEM,
        db_index=True,
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    link_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
        ]

    def __str__(self) -> str:
        return f"[{self.category}] {self.title} -> {self.recipient.username}"
