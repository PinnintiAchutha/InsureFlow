"""Payment Ledger, Refund, and Agent Commission models for InsureFlow."""
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from agents.models import Agent
from core.models import TimeStampedModel
from customers.models import Customer
from policies.models import InsurancePolicy


LOCAL_LEDGER_DISCLAIMER = (
    "Simulated local payment ledger entry only. No real money has been transferred."
)


class PaymentStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    COMPLETED = "COMPLETED", "Completed"
    FAILED = "FAILED", "Failed"
    REFUNDED = "REFUNDED", "Refunded"
    RECONCILED = "RECONCILED", "Reconciled"


class PaymentMethod(models.TextChoices):
    LOCAL_LEDGER = "LOCAL_LEDGER", "Local Ledger Transfer"
    SIMULATED_CARD = "SIMULATED_CARD", "Simulated Card"
    SIMULATED_ACH = "SIMULATED_ACH", "Simulated Bank ACH"
    CHECK = "CHECK", "Check"
    CASH = "CASH", "Cash"


class PaymentRecord(TimeStampedModel):
    """Local simulated premium payment and installment ledger record."""

    receipt_number = models.CharField(max_length=35, unique=True, db_index=True)
    policy = models.ForeignKey(InsurancePolicy, on_delete=models.PROTECT, related_name="payments")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    payment_method = models.CharField(
        max_length=25,
        choices=PaymentMethod.choices,
        default=PaymentMethod.LOCAL_LEDGER,
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.COMPLETED,
        db_index=True,
    )
    due_date = models.DateField(null=True, blank=True, db_index=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    installment_number = models.PositiveIntegerField(default=1)
    reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    ledger_disclaimer = models.TextField(default=LOCAL_LEDGER_DISCLAIMER)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["policy", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.receipt_number} - ${self.amount} ({self.status})"


class RefundRecord(TimeStampedModel):
    """Local simulated refund ledger record."""

    refund_number = models.CharField(max_length=35, unique=True, db_index=True)
    payment = models.ForeignKey(PaymentRecord, on_delete=models.PROTECT, related_name="refunds")
    policy = models.ForeignKey(InsurancePolicy, on_delete=models.PROTECT, related_name="refunds")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    reason = models.TextField()
    processed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    processed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.refund_number} - ${self.amount}"


class Commission(TimeStampedModel):
    """Agent commission earned from policy premium payments."""

    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name="commissions")
    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="commissions")
    payment = models.ForeignKey(PaymentRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="commissions")
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=[("PENDING", "Pending"), ("PAID", "Paid")],
        default="PENDING",
        db_index=True,
    )
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.agent.agent_code} - ${self.commission_amount} ({self.policy.policy_number})"
