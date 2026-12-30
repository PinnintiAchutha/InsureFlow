"""Rule-based claim triage and severity assessment helpers."""
from decimal import Decimal
from claims.models import Claim


def evaluate_claim_triage(claim: Claim) -> dict:
    """
    Evaluate internal claim triage flags (severity tier, high-ratio flag, early-claim flag).
    Returns a dictionary of triage metadata for adjuster prioritization.
    """
    flags = []
    coverage_ratio = (
        (claim.claimed_amount / claim.policy.coverage_amount)
        if claim.policy.coverage_amount > Decimal("0.00")
        else Decimal("0.00")
    )
    if coverage_ratio >= Decimal("0.50"):
        flags.append("HIGH_COVERAGE_RATIO")
    if (claim.incident_date - claim.policy.start_date).days <= 30:
        flags.append("EARLY_POLICY_INCIDENT")

    prior_claims = Claim.objects.filter(policy=claim.policy).exclude(pk=claim.pk).count()
    if prior_claims >= 2:
        flags.append("FREQUENT_CLAIMANT")

    if len(flags) >= 2 or coverage_ratio >= Decimal("0.75"):
        priority = "HIGH"
    elif len(flags) == 1:
        priority = "MEDIUM"
    else:
        priority = "STANDARD"

    return {
        "claim_number": claim.claim_number,
        "priority": priority,
        "flags": flags,
        "coverage_ratio": float(round(coverage_ratio, 4)),
    }


def assign_adjuster(claim: Claim, *, adjuster, actor=None) -> Claim:
    """Assign an internal staff adjuster to a claim."""
    claim.assigned_adjuster = adjuster
    claim.save(update_fields=["assigned_adjuster", "updated_at"])
    return claim
