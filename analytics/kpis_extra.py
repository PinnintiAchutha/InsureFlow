"""Additional portfolio KPI helpers for analytics."""
from decimal import Decimal
from django.db.models import Sum
from policies.models import InsurancePolicy, PolicyStatus


def get_total_active_sum_insured() -> Decimal:
    """Return total coverage_amount across all ACTIVE policies."""
    return (
        InsurancePolicy.objects.filter(status=PolicyStatus.ACTIVE).aggregate(total=Sum("coverage_amount"))["total"]
        or Decimal("0.00")
    )
