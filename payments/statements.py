"""Customer billing statement and receipt summary generator."""
from decimal import Decimal
from django.db.models import Sum
from customers.models import Customer
from payments.models import PaymentRecord, PaymentStatus


def get_customer_billing_statement(customer: Customer) -> dict:
    """Build a local billing ledger summary for a customer."""
    payments = PaymentRecord.objects.filter(customer=customer).select_related("policy")
    total_completed = (
        payments.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )
    return {
        "customer_number": customer.customer_number,
        "full_name": customer.full_name,
        "payment_count": payments.count(),
        "total_completed": total_completed,
    }
