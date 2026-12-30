"""Service layer for Local Simulated Payment Ledger, Refunds, and Commissions."""
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from core.utils import generate_reference_number
from payments.models import (
    Commission,
    LOCAL_LEDGER_DISCLAIMER,
    PaymentMethod,
    PaymentRecord,
    PaymentStatus,
    RefundRecord,
)


@transaction.atomic
def record_payment(
    *,
    policy,
    amount: Decimal,
    payment_method: str = PaymentMethod.LOCAL_LEDGER,
    installment_number: int = 1,
    due_date=None,
    recorded_by=None,
    notes: str = "",
) -> PaymentRecord:
    """Record a simulated local payment and generate agent commission if applicable."""
    payment = PaymentRecord.objects.create(
        receipt_number=generate_reference_number("IF-RCP"),
        policy=policy,
        customer=policy.customer,
        amount=amount,
        payment_method=payment_method,
        status=PaymentStatus.COMPLETED,
        due_date=due_date or timezone.now().date(),
        paid_at=timezone.now(),
        installment_number=installment_number,
        recorded_by=recorded_by,
        notes=notes,
        ledger_disclaimer=LOCAL_LEDGER_DISCLAIMER,
    )

    if policy.agent:
        rate = policy.agent.commission_rate
        comm_amt = (amount * (rate / Decimal("100"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        Commission.objects.create(
            agent=policy.agent,
            policy=policy,
            payment=payment,
            commission_rate=rate,
            commission_amount=comm_amt,
            status="PENDING",
        )

    log_audit_event(
        actor=recorded_by,
        action=AuditAction.CREATE,
        model_name="PaymentRecord",
        object_id=payment.pk,
        object_repr=payment.receipt_number,
        notes=f"Recorded simulated local payment of ${amount} for {policy.policy_number}",
    )
    return payment


@transaction.atomic
def process_refund(
    *,
    payment: PaymentRecord,
    amount: Decimal,
    reason: str,
    processed_by=None,
) -> RefundRecord:
    """Record a simulated local refund against a completed payment."""
    if amount > payment.amount:
        raise ValueError("Refund amount cannot exceed original payment amount.")
    refund = RefundRecord.objects.create(
        refund_number=generate_reference_number("IF-RFD"),
        payment=payment,
        policy=payment.policy,
        amount=amount,
        reason=reason,
        processed_by=processed_by,
    )
    payment.status = PaymentStatus.REFUNDED
    payment.save(update_fields=["status", "updated_at"])
    log_audit_event(
        actor=processed_by,
        action=AuditAction.CREATE,
        model_name="RefundRecord",
        object_id=refund.pk,
        object_repr=refund.refund_number,
        notes=f"Refunded ${amount}: {reason}",
    )
    return refund


def reconcile_payment(payment: PaymentRecord, *, actor=None) -> PaymentRecord:
    """Mark a local payment ledger entry as reconciled."""
    payment.reconciled = True
    payment.reconciled_at = timezone.now()
    payment.status = PaymentStatus.RECONCILED
    payment.save(update_fields=["reconciled", "reconciled_at", "status", "updated_at"])
    return payment


def get_outstanding_balance(policy) -> Decimal:
    """Calculate remaining balance on a policy's total premium."""
    paid = (
        policy.payments.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
    refunded = policy.refunds.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    net_paid = paid - refunded
    return max(Decimal("0.00"), policy.total_premium - net_paid)


def generate_installment_schedule(policy, num_installments: int = 4) -> list[dict]:
    """Generate an installment schedule preview for a policy."""
    per_inst = (policy.total_premium / Decimal(num_installments)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    schedule = []
    for idx in range(1, num_installments + 1):
        due = policy.start_date + timedelta(days=(idx - 1) * 30)
        schedule.append({"installment_number": idx, "due_date": due, "amount": per_inst})
    return schedule
