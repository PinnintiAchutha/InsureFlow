"""Optimized database query selectors for Insurance Policies."""
from datetime import timedelta
from django.db.models import Count, Prefetch, QuerySet, Sum
from django.utils import timezone
from policies.models import InsurancePolicy, PolicyCoverage, PolicyStatus


def get_active_policies_optimized() -> QuerySet[InsurancePolicy]:
    """Return active policies with related customer, product, and agent preloaded."""
    return (
        InsurancePolicy.objects.filter(status=PolicyStatus.ACTIVE)
        .select_related("customer", "product", "agent__user")
        .prefetch_related(Prefetch("coverages", queryset=PolicyCoverage.objects.filter(is_included=True)))
    )


def get_expiring_policies_within(days: int = 30) -> QuerySet[InsurancePolicy]:
    """Return active policies expiring within the given number of days."""
    today = timezone.now().date()
    cutoff = today + timedelta(days=days)
    return (
        InsurancePolicy.objects.filter(status=PolicyStatus.ACTIVE, end_date__range=(today, cutoff))
        .select_related("customer", "product", "agent__user")
        .order_by("end_date")
    )


def get_policy_portfolio_summary() -> dict:
    """Return aggregated policy counts and coverage totals grouped by status."""
    rows = InsurancePolicy.objects.values("status").annotate(
        count=Count("id"),
        total_coverage=Sum("coverage_amount"),
        total_premium=Sum("total_premium"),
    )
    return {row["status"]: row for row in rows}
