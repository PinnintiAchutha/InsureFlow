"""Claim reserve estimation and payout variance tracking."""
from decimal import Decimal
from django.db.models import Sum
from claims.models import Claim, ClaimStatus


def get_open_claim_reserves() -> Decimal:
    """Estimate total financial reserve needed for open (non-settled, non-rejected) claims."""
    total = (
        Claim.objects.exclude(status__in=[ClaimStatus.SETTLED, ClaimStatus.REJECTED]).aggregate(
            total=Sum("claimed_amount")
        )["total"]
        or Decimal("0.00")
    )
    return total


def calculate_claim_payout_variance(claim: Claim) -> Decimal:
    """Return difference between claimed amount and settled amount."""
    return claim.claimed_amount - claim.settled_amount
