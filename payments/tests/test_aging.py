"""Tests for payment aging bucket classifier."""
from datetime import date
from decimal import Decimal
from payments.aging import classify_payment_aging_bucket
from payments.models import PaymentRecord, PaymentStatus


def test_payment_aging_buckets():
    as_of = date(2026, 4, 15)
    assert classify_payment_aging_bucket(PaymentRecord(status=PaymentStatus.PENDING, due_date=date(2026, 4, 20), amount=Decimal("100")), as_of=as_of) == "CURRENT"
    assert classify_payment_aging_bucket(PaymentRecord(status=PaymentStatus.PENDING, due_date=date(2026, 4, 1), amount=Decimal("100")), as_of=as_of) == "1_30_DAYS"
    assert classify_payment_aging_bucket(PaymentRecord(status=PaymentStatus.PENDING, due_date=date(2026, 3, 1), amount=Decimal("100")), as_of=as_of) == "31_60_DAYS"
    assert classify_payment_aging_bucket(PaymentRecord(status=PaymentStatus.PENDING, due_date=date(2026, 1, 1), amount=Decimal("100")), as_of=as_of) == "60_PLUS_DAYS"
