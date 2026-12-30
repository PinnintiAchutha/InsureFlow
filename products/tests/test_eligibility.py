"""Tests for product age eligibility checker."""
import pytest
from products.eligibility import is_applicant_eligible_by_age
from products.models import InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
def test_product_age_eligibility():
    seed_default_products()
    prod = InsuranceProduct.objects.first()
    assert is_applicant_eligible_by_age(prod, 35) is True
    assert is_applicant_eligible_by_age(prod, 10) is False
    assert is_applicant_eligible_by_age(prod, 110) is False
