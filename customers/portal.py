"""Customer self-service portal services."""
from decimal import Decimal
from django.db.models import Sum
from claims.models import Claim
from customers.models import Customer
from payments.models import PaymentRecord, PaymentStatus
from policies.models import InsurancePolicy, PolicyStatus


def get_customer_portal_summary(customer: Customer) -> dict:
    """Aggregate policies, claims, and payment totals for a customer's self-service portal."""
    policies = InsurancePolicy.objects.filter(customer=customer).select_related("product")
    claims = Claim.objects.filter(customer=customer).select_related("policy")
    total_paid = (
        PaymentRecord.objects.filter(
            customer=customer,
            status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED],
        ).aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )
    return {
        "customer": customer,
        "total_policies": policies.count(),
        "active_policies": policies.filter(status=PolicyStatus.ACTIVE).count(),
        "total_claims": claims.count(),
        "total_paid": total_paid,
        "recent_policies": list(policies[:5]),
        "recent_claims": list(claims[:5]),
    }


def update_customer_nominee(
    customer: Customer,
    *,
    nominee_name: str,
    nominee_relationship: str,
    nominee_phone: str = "",
    nominee_email: str = "",
) -> Customer:
    """Allow updating customer nominee details from the portal."""
    customer.nominee_name = nominee_name.strip()
    customer.nominee_relationship = nominee_relationship.strip()
    customer.nominee_phone = nominee_phone.strip()
    customer.nominee_email = nominee_email.strip()
    customer.save(
        update_fields=[
            "nominee_name",
            "nominee_relationship",
            "nominee_phone",
            "nominee_email",
            "updated_at",
        ]
    )
    return customer
