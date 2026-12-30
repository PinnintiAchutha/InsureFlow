"""Administration and SystemConfiguration models for InsureFlow."""
from django.conf import settings
from django.db import models
from core.models import TimeStampedModel


class SystemConfiguration(TimeStampedModel):
    """Key-value local system configuration store."""

    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField()
    value_type = models.CharField(
        max_length=20,
        choices=[("STRING", "String"), ("INT", "Integer"), ("FLOAT", "Float"), ("BOOL", "Boolean"), ("JSON", "JSON")],
        default="STRING",
    )
    description = models.TextField(blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["key"]

    def __str__(self) -> str:
        return f"{self.key} = {self.value[:40]}"
