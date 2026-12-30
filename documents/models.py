"""Document Management models for InsureFlow."""
from django.conf import settings
from django.db import models
from claims.models import Claim
from core.models import SoftDeleteModel
from core.utils import validate_file_extension, validate_file_size
from customers.models import Customer
from policies.models import InsurancePolicy


class DocumentCategory(models.TextChoices):
    POLICY = "POLICY", "Policy Document"
    CLAIM = "CLAIM", "Claim Document"
    CUSTOMER = "CUSTOMER", "Customer Document"
    IDENTITY = "IDENTITY", "Identity Verification"
    GENERAL = "GENERAL", "General Record"


class Document(SoftDeleteModel):
    """Secure local document repository with categorization and access control."""

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=DocumentCategory.choices, default=DocumentCategory.GENERAL, db_index=True)
    file = models.FileField(
        upload_to="insureflow_documents/%Y/%m/",
        validators=[validate_file_extension, validate_file_size],
    )
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True, related_name="documents")
    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, null=True, blank=True, related_name="documents")
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, null=True, blank=True, related_name="general_documents")
    file_size_bytes = models.PositiveBigIntegerField(default=0)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    is_confidential = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.get_category_display()})"
