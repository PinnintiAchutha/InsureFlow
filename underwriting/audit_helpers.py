"""Underwriting decision SLA and pending queue analyzer."""
from underwriting.models import UnderwritingDecision, UnderwritingRecord


def get_underwriting_queue_summary() -> dict:
    """Return counts of underwriting records by decision status."""
    return {
        "pending": UnderwritingRecord.objects.filter(decision=UnderwritingDecision.PENDING).count(),
        "approved": UnderwritingRecord.objects.filter(decision=UnderwritingDecision.APPROVED).count(),
        "rejected": UnderwritingRecord.objects.filter(decision=UnderwritingDecision.REJECTED).count(),
        "referred": UnderwritingRecord.objects.filter(decision=UnderwritingDecision.REFERRED).count(),
    }
