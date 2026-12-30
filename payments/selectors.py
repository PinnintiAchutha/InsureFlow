"""Optimized query selectors for Payment Ledger."""
from decimal import Decimal
from django.db.models import QuerySet, Sum
from payments.models import PaymentRecord, PaymentStatus


def get_unreconciled_payments() -> QuerySet[PaymentRecord]:
    """Return completed payments awaiting reconciliation."""
    return (
        PaymentRecord.objects.filter(status=PaymentStatus.COMPLETED, reconciled=False)
        .select_related("policy", "customer")
        .order_by("created_at")
    )


def get_total_ledger_revenue() -> Decimal:
    """Return sum of all completed and reconciled local ledger payments."""
    return (
        PaymentRecord.objects.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
