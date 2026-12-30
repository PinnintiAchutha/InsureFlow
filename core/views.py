"""Core landing and role-based dashboard views for InsureFlow."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def landing_view(request):
    """Public enterprise landing page."""
    return render(request, "core/landing.html")


@login_required
def dashboard_view(request):
    """Role-aware dashboard router."""
    user = request.user
    context = {
        "role": user.role,
        "role_display": user.get_role_display(),
    }
    return render(request, "core/dashboard.html", context)
