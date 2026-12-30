"""Policy pro-rata refund and cancellation fee calculators."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from policies.models import InsurancePolicy


def calculate_prorata_refund(policy: InsurancePolicy, *, as_of_date: date, admin_fee_percent: Decimal = Decimal("5.00")) -> Decimal:
    """Compute pro-rata unearned premium refund minus local administrative fee."""
    if as_of_date >= policy.end_date:
        return Decimal("0.00")
    total_days = max(1, (policy.end_date - policy.start_date).days)
    remaining_days = max(0, (policy.end_date - as_of_date).days)
    unearned = (policy.total_premium * Decimal(remaining_days) / Decimal(total_days)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    fee = (unearned * (admin_fee_percent / Decimal("100"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return max(Decimal("0.00"), unearned - fee)
