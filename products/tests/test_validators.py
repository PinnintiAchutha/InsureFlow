"""Tests for product coverage and duration validators."""
from decimal import Decimal
import pytest
from django.core.exceptions import ValidationError
from products.models import InsuranceProduct
from products.services import seed_default_products
from products.validators import validate_coverage_for_product, validate_duration_for_product


@pytest.mark.django_db
def test_product_bounds_validators():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    validate_coverage_for_product(prod, prod.min_coverage)
    validate_duration_for_product(prod, prod.min_duration_months)

    with pytest.raises(ValidationError):
        validate_coverage_for_product(prod, Decimal("1.00"))
    with pytest.raises(ValidationError):
        validate_duration_for_product(prod, 9999)
