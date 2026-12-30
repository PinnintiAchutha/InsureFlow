"""Service layer for Agent management and performance metrics."""
from decimal import Decimal
from django.db import transaction
from django.db.models import Sum
from audit.models import AuditAction
from audit.services import log_audit_event
from authentication.models import User, UserRole
from core.utils import generate_reference_number
from agents.models import Agent


@transaction.atomic
def register_agent(
    *,
    username: str,
    email: str,
    password: str,
    license_number: str,
    first_name: str = "",
    last_name: str = "",
    territory: str = "",
    agency_name: str = "",
    commission_rate: Decimal = Decimal("10.00"),
    license_expiry=None,
    actor=None,
) -> Agent:
    """Create a User with AGENT role and corresponding Agent profile."""
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=UserRole.AGENT,
        is_verified=True,
    )
    agent = Agent.objects.create(
        user=user,
        agent_code=generate_reference_number("IF-AGT"),
        license_number=license_number,
        license_expiry=license_expiry,
        territory=territory,
        agency_name=agency_name,
        commission_rate=commission_rate,
    )
    log_audit_event(
        actor=actor,
        action=AuditAction.CREATE,
        model_name="Agent",
        object_id=agent.pk,
        object_repr=str(agent),
        notes=f"Registered agent in territory {territory}",
    )
    return agent


def get_agent_performance_summary(agent: Agent) -> dict:
    """Return operational metrics for an agent across assigned customers, policies, and commissions."""
    assigned_customers = agent.customers.count() if hasattr(agent, "customers") else 0
    policies_count = agent.policies.count() if hasattr(agent, "policies") else 0
    active_policies = (
        agent.policies.filter(status="ACTIVE").count() if hasattr(agent, "policies") else 0
    )
    total_commission = Decimal("0.00")
    if hasattr(agent, "commissions"):
        agg = agent.commissions.aggregate(total=Sum("commission_amount"))
        total_commission = agg["total"] or Decimal("0.00")
    return {
        "assigned_customers": assigned_customers,
        "total_policies": policies_count,
        "active_policies": active_policies,
        "total_commission": total_commission,
    }
