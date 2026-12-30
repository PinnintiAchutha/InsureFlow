"""Financial insurance ratios: loss ratio, average claim severity, and policy retention."""
from decimal import Decimal
from django.db.models import Avg, Sum
from claims.models import Claim, ClaimStatus
from payments.models import PaymentRecord, PaymentStatus
from policies.models import InsurancePolicy, PolicyStatus


def calculate_loss_ratio() -> float:
    """Compute local loss ratio = (Total Settled Claims / Total Earned Premiums) * 100."""
    settled = Claim.objects.filter(status=ClaimStatus.SETTLED).aggregate(total=Sum("settled_amount"))["total"] or Decimal("0.00")
    earned = (
        PaymentRecord.objects.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
    if earned <= Decimal("0.00"):
        return 0.0
    return round(float((settled / earned) * Decimal("100")), 2)


def get_claim_severity_metrics() -> dict:
    """Return average claimed and settled amounts across claims."""
    agg = Claim.objects.aggregate(avg_claimed=Avg("claimed_amount"), avg_settled=Avg("settled_amount"))
    return {
        "avg_claimed": round(float(agg["avg_claimed"] or 0), 2),
        "avg_settled": round(float(agg["avg_settled"] or 0), 2),
    }


def get_policy_retention_rate() -> float:
    """Compute percentage of non-draft policies that remain ACTIVE."""
    non_draft = InsurancePolicy.objects.exclude(status=PolicyStatus.DRAFT)
    total = non_draft.count()
    if total == 0:
        return 0.0
    active = non_draft.filter(status=PolicyStatus.ACTIVE).count()
    return round((active / total) * 100, 2)
