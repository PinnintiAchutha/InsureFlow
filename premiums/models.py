"""Premium calculation models for InsureFlow."""
from decimal import Decimal
from django.conf import settings
from django.db import models
from core.models import TimeStampedModel
from customers.models import Customer
from policies.models import PaymentFrequency
from products.models import InsuranceProduct


LOCAL_ESTIMATE_DISCLAIMER = (
    "Internal local calculation estimate only based on configurable InsureFlow rules. "
    "Not an actual insurer-approved quotation."
)


class PremiumCalculation(TimeStampedModel):
    """Stores itemized local premium calculation results and applied rules."""

    product = models.ForeignKey(InsuranceProduct, on_delete=models.CASCADE, related_name="premium_calculations")
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name="premium_calculations")
    calculated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    coverage_amount = models.DecimalField(max_digits=14, decimal_places=2)
    duration_months = models.PositiveIntegerField(default=12)
    applicant_age = models.PositiveIntegerField(default=30)
    risk_factor = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("1.00"))
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    additional_coverage_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    base_premium = models.DecimalField(max_digits=12, decimal_places=2)
    age_adjustment = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_premium = models.DecimalField(max_digits=12, decimal_places=2)
    installment_frequency = models.CharField(max_length=20, choices=PaymentFrequency.choices, default=PaymentFrequency.ANNUAL)
    installment_count = models.PositiveIntegerField(default=1)
    installment_amount = models.DecimalField(max_digits=12, decimal_places=2)
    rules_applied = models.JSONField(default=dict, blank=True)
    disclaimer_text = models.TextField(default=LOCAL_ESTIMATE_DISCLAIMER)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Calc #{self.pk}: {self.product.code} - ${self.total_premium}"
