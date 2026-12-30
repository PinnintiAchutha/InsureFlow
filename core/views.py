"""Core landing and role-based dashboard views for InsureFlow."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from claims.models import Claim, ClaimStatus
from claims.services import get_claims_for_user
from policies.models import PolicyStatus
from policies.services import get_policies_for_user


def landing_view(request):
    """Public enterprise landing page."""
    return render(request, "core/landing.html")


@login_required
def dashboard_view(request):
    """Role-aware dashboard displaying live KPIs and recent records."""
    user = request.user
    policies_qs = get_policies_for_user(user)
    claims_qs = get_claims_for_user(user)

    context = {
        "role": user.role,
        "role_display": user.get_role_display(),
        "active_policies_count": policies_qs.filter(status=PolicyStatus.ACTIVE).count(),
        "total_policies_count": policies_qs.count(),
        "open_claims_count": claims_qs.exclude(status__in=[ClaimStatus.SETTLED, ClaimStatus.REJECTED]).count(),
        "recent_policies": policies_qs[:5],
        "recent_claims": claims_qs[:5],
    }
    return render(request, "core/dashboard.html", context)
