"""Renewal grace period calculation helpers."""
from datetime import date, timedelta
from renewals.models import Renewal


def is_within_grace_period(renewal: Renewal, *, as_of: date, grace_days: int = 15) -> bool:
    """Return True if as_of is between previous_end_date and grace_days after it."""
    grace_end = renewal.previous_end_date + timedelta(days=grace_days)
    return renewal.previous_end_date <= as_of <= grace_end
