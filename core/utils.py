"""Shared utility functions for InsureFlow."""
import os
import secrets
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone


def generate_reference_number(prefix: str) -> str:
    """Generate a unique, human-readable reference number with date and random hex."""
    date_part = timezone.now().strftime("%Y%m%d")
    random_part = secrets.token_hex(3).upper()
    return f"{prefix}-{date_part}-{random_part}"


def validate_file_extension(file_obj) -> None:
    """Validate uploaded file extension against allowed extensions."""
    ext = os.path.splitext(file_obj.name)[1].lower()
    allowed = getattr(
        settings,
        "ALLOWED_UPLOAD_EXTENSIONS",
        [".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx", ".csv", ".xlsx"],
    )
    if ext not in allowed:
        raise ValidationError(
            f"Unsupported file extension '{ext}'. Allowed: {', '.join(allowed)}"
        )


def validate_file_size(file_obj, max_mb: int = 10) -> None:
    """Validate uploaded file size."""
    max_bytes = max_mb * 1024 * 1024
    if file_obj.size > max_bytes:
        raise ValidationError(f"File size exceeds maximum limit of {max_mb} MB.")


def format_currency(amount: Decimal | float | int) -> str:
    """Format monetary amount using configured currency symbol."""
    symbol = getattr(settings, "INSUREFLOW_SETTINGS", {}).get("CURRENCY_SYMBOL", "$")
    return f"{symbol}{Decimal(str(amount)):,.2f}"
