"""Rule-based claim anomaly and duplicate-incident screening."""
from claims.models import Claim


def has_duplicate_incident_date(claim: Claim) -> bool:
    """Check if another claim on the same policy shares the exact incident_date."""
    return Claim.objects.filter(policy=claim.policy, incident_date=claim.incident_date).exclude(pk=claim.pk).exists()
