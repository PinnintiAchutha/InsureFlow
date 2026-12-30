"""Endorsement eligibility and coverage delta validation rules."""
from decimal import Decimal
from policies.models import InsurancePolicy, PolicyStatus


def can_endorse_policy(policy: InsurancePolicy) -> bool:
    """Return True if policy is in an endorsable state."""
    return policy.status in (PolicyStatus.ACTIVE, PolicyStatus.DRAFT)


def validate_endorsement_delta(policy: InsurancePolicy, delta: Decimal) -> bool:
    """Check whether proposed coverage delta stays within product bounds."""
    resulting = policy.coverage_amount + delta
    return policy.product.min_coverage <= resulting <= policy.product.max_coverage
