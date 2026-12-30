"""Service layer for Customer management."""
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from core.utils import generate_reference_number
from customers.models import Customer, VerificationStatus


@transaction.atomic
def create_customer(*, actor=None, **data) -> Customer:
    """Create a new customer with an auto-generated customer number."""
    if not data.get("customer_number"):
        data["customer_number"] = generate_reference_number("IF-CUS")
    customer = Customer.objects.create(**data)
    log_audit_event(
        actor=actor,
        action=AuditAction.CREATE,
        model_name="Customer",
        object_id=customer.pk,
        object_repr=str(customer),
        notes="Customer registered",
    )
    return customer


@transaction.atomic
def verify_customer(customer: Customer, *, status: str, verified_by, notes: str = "") -> Customer:
    """Update customer verification status."""
    if status not in VerificationStatus.values:
        raise ValueError(f"Invalid verification status: {status}")
    customer.verification_status = status
    customer.verified_by = verified_by
    customer.verified_at = timezone.now()
    if notes:
        customer.notes = f"{customer.notes}\n{notes}".strip()
    customer.save(update_fields=["verification_status", "verified_by", "verified_at", "notes", "updated_at"])
    log_audit_event(
        actor=verified_by,
        action=AuditAction.APPROVE if status == VerificationStatus.VERIFIED else AuditAction.REJECT,
        model_name="Customer",
        object_id=customer.pk,
        object_repr=str(customer),
        changes={"verification_status": status},
        notes=notes,
    )
    return customer


def search_customers(query: str = "", verification_status: str = "", user=None):
    """Filter customers by search query, verification status, and user role."""
    qs = Customer.objects.select_related("assigned_agent__user", "user").all()
    if user and not (user.is_superuser or user.role in ("ADMIN", "STAFF")):
        if user.role == "AGENT":
            qs = qs.filter(assigned_agent__user=user)
        else:
            qs = qs.filter(user=user)
    if query:
        qs = qs.filter(
            Q(customer_number__icontains=query)
            | Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
            | Q(city__icontains=query)
        )
    if verification_status:
        qs = qs.filter(verification_status=verification_status)
    return qs
