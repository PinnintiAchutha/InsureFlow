"""Agent territory distribution statistics."""
from django.db.models import Count
from agents.models import Agent


def get_agent_counts_by_territory() -> dict:
    """Return active agent counts grouped by territory."""
    rows = Agent.objects.filter(is_active_agent=True).values("territory").annotate(count=Count("id"))
    return {r["territory"] or "Unassigned": r["count"] for r in rows}
