"""Validation helpers for InsuranceProduct bounds."""
from decimal import Decimal
from django.core.exceptions import ValidationError
from products.models import InsuranceProduct


def validate_coverage_for_product(product: InsuranceProduct, coverage_amount: Decimal) -> None:
    """Ensure requested coverage falls within product min/max bounds."""
    if coverage_amount < product.min_coverage or coverage_amount > product.max_coverage:
        raise ValidationError(
            f"Coverage ${coverage_amount} is outside [{product.min_coverage}, {product.max_coverage}] for {product.code}."
        )


def validate_duration_for_product(product: InsuranceProduct, duration_months: int) -> None:
    """Ensure requested duration falls within product min/max months."""
    if duration_months < product.min_duration_months or duration_months > product.max_duration_months:
        raise ValidationError(
            f"Duration {duration_months}m is outside [{product.min_duration_months}, {product.max_duration_months}] for {product.code}."
        )
