"""Product adoption and average coverage statistics."""
from django.db.models import Avg, Count
from products.models import InsuranceProduct


def get_product_adoption_stats() -> list[dict]:
    """Return policy count and average coverage amount per active insurance product."""
    return list(
        InsuranceProduct.objects.filter(is_active=True)
        .annotate(policy_count=Count("policies"), avg_coverage=Avg("policies__coverage_amount"))
        .values("code", "name", "category", "policy_count", "avg_coverage")
        .order_by("-policy_count")
    )
