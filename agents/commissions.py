"""Agent commission payout batching, tier bonuses, and leaderboard services."""
from decimal import Decimal
from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone
from agents.models import Agent
from payments.models import Commission


@transaction.atomic
def settle_agent_commissions(agent: Agent) -> tuple[int, Decimal]:
    """Mark all pending commissions for an agent as PAID and return count and total."""
    pending = Commission.objects.filter(agent=agent, status="PENDING")
    total = pending.aggregate(total=Sum("commission_amount"))["total"] or Decimal("0.00")
    count = pending.update(status="PAID", paid_at=timezone.now())
    return count, total


def calculate_agent_tier_bonus(active_policy_count: int, total_commission: Decimal) -> Decimal:
    """Compute local tier bonus based on active policy volume."""
    if active_policy_count >= 25:
        rate = Decimal("0.15")
    elif active_policy_count >= 10:
        rate = Decimal("0.10")
    elif active_policy_count >= 5:
        rate = Decimal("0.05")
    else:
        rate = Decimal("0.00")
    return (total_commission * rate).quantize(Decimal("0.01"))


def get_territory_leaderboard(limit: int = 10) -> list[dict]:
    """Return top-performing agents ranked by commission earned and policies sold."""
    return list(
        Agent.objects.filter(is_active_agent=True)
        .annotate(
            policies_sold=Count("policies"),
            commission_total=Sum("commissions__commission_amount"),
        )
        .values("agent_code", "territory", "user__username", "policies_sold", "commission_total")
        .order_by("-commission_total", "-policies_sold")[:limit]
    )
