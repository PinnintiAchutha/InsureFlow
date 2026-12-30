"""Claim turnaround time and adjuster workload metrics."""
from django.db.models import Count
from claims.models import Claim, ClaimStatus


def get_adjuster_workload() -> list[dict]:
    """Return active open claim counts grouped by assigned adjuster."""
    return list(
        Claim.objects.exclude(status__in=[ClaimStatus.SETTLED, ClaimStatus.REJECTED])
        .filter(assigned_adjuster__isnull=False)
        .values("assigned_adjuster__username")
        .annotate(open_claims=Count("id"))
        .order_by("-open_claims")
    )
