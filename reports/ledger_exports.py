"""Ledger summary CSV helper for reports."""
from decimal import Decimal
from django.db.models import Sum
from payments.models import PaymentRecord, PaymentStatus


def get_ledger_reconciliation_ratio() -> float:
    """Return percentage of completed/reconciled payments that are reconciled."""
    qs = PaymentRecord.objects.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED])
    total = qs.count()
    if total == 0:
        return 0.0
    rec = qs.filter(reconciled=True).count()
    return round((rec / total) * 100, 2)
