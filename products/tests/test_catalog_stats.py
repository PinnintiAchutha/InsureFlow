"""Tests for product adoption statistics."""
import pytest
from products.catalog_stats import get_product_adoption_stats
from products.services import seed_default_products


@pytest.mark.django_db
def test_product_adoption_stats():
    seed_default_products()
    stats = get_product_adoption_stats()
    assert len(stats) == 6
