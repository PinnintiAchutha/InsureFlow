"""Optimized query selectors for Claims."""
from django.db.models import Count, QuerySet, Sum
from claims.models import Claim, ClaimStatus


def get_open_claims_with_details() -> QuerySet[Claim]:
    """Return open claims with policy, customer, and adjuster preloaded."""
    return (
        Claim.objects.exclude(status__in=[ClaimStatus.SETTLED, ClaimStatus.REJECTED])
        .select_related("policy__product", "customer", "assigned_adjuster")
        .prefetch_related("documents")
    )


def get_claims_summary_by_status() -> dict:
    """Return claim counts and claimed/settled totals grouped by status."""
    rows = Claim.objects.values("status").annotate(
        count=Count("id"),
        total_claimed=Sum("claimed_amount"),
        total_settled=Sum("settled_amount"),
    )
    return {row["status"]: row for row in rows}
