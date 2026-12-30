"""Tests for Insurance Products module."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products


@pytest.mark.django_db
class TestProductsModule:
    def test_seed_default_products_covers_all_categories(self):
        count = seed_default_products()
        assert count == 6
        assert seed_default_products() == 0  # idempotent
        cats = set(InsuranceProduct.objects.values_list("category", flat=True))
        assert cats == set(InsuranceCategory.values)

    def test_product_views_and_api(self, client):
        seed_default_products()
        cust = User.objects.create_user(username="c_prod", email="cp@ex.com", password="Password123!", role=UserRole.CUSTOMER)
        client.force_login(cust)
        assert client.get(reverse("products:list")).status_code == 200
        assert client.get(reverse("products:compare")).status_code == 200

        api = APIClient()
        api.force_authenticate(user=cust)
        resp = api.get("/api/v1/products/")
        assert resp.status_code == 200
        assert len(resp.data["results"]) == 6
