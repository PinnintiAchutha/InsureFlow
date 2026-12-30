"""Tests for renewal grace period helper."""
from datetime import date
from decimal import Decimal
from renewals.grace_rules import is_within_grace_period
from renewals.models import Renewal


def test_renewal_grace_period():
    r = Renewal(previous_end_date=date(2026, 5, 1), new_start_date=date(2026, 5, 2), new_end_date=date(2027, 5, 1), renewal_premium=Decimal("500"))
    assert is_within_grace_period(r, as_of=date(2026, 5, 10), grace_days=15) is True
    assert is_within_grace_period(r, as_of=date(2026, 5, 25), grace_days=15) is False
