"""Configurable local premium discount, deductible, and bundle rule presets."""
from decimal import Decimal


DEDUCTIBLE_DISCOUNT_TIERS = [
    (Decimal("2500.00"), Decimal("10.00")),
    (Decimal("1000.00"), Decimal("5.00")),
    (Decimal("500.00"), Decimal("2.00")),
]


def get_deductible_discount_percent(deductible: Decimal) -> Decimal:
    """Return additional discount percentage for higher deductibles."""
    for threshold, discount in DEDUCTIBLE_DISCOUNT_TIERS:
        if deductible >= threshold:
            return discount
    return Decimal("0.00")


def get_multi_policy_bundle_discount(active_policy_count: int) -> Decimal:
    """Return loyalty bundle discount based on customer's existing active policies."""
    if active_policy_count >= 3:
        return Decimal("12.00")
    if active_policy_count == 2:
        return Decimal("8.00")
    if active_policy_count == 1:
        return Decimal("4.00")
    return Decimal("0.00")
