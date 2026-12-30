"""Payment aging bucket classifier for overdue pending payments."""
from datetime import date
from payments.models import PaymentRecord, PaymentStatus


def classify_payment_aging_bucket(payment: PaymentRecord, *, as_of: date) -> str:
    """Classify a pending payment into aging buckets relative to due_date."""
    if payment.status != PaymentStatus.PENDING or not payment.due_date:
        return "CURRENT"
    days_overdue = (as_of - payment.due_date).days
    if days_overdue <= 0:
        return "CURRENT"
    if days_overdue <= 30:
        return "1_30_DAYS"
    if days_overdue <= 60:
        return "31_60_DAYS"
    return "60_PLUS_DAYS"
