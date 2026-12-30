"""Configurable local premium calculation engine."""
from decimal import Decimal, ROUND_HALF_UP
from policies.models import PaymentFrequency
from premiums.models import LOCAL_ESTIMATE_DISCLAIMER, PremiumCalculation
from products.models import InsuranceCategory, InsuranceProduct


AGE_RISK_TIERS = [
    (0, 24, Decimal("1.10")),
    (25, 45, Decimal("1.00")),
    (46, 60, Decimal("1.25")),
    (61, 120, Decimal("1.55")),
]

FREQUENCY_DIVISORS = {
    PaymentFrequency.MONTHLY: 12,
    PaymentFrequency.QUARTERLY: 4,
    PaymentFrequency.SEMI_ANNUAL: 2,
    PaymentFrequency.ANNUAL: 1,
}


def get_age_risk_factor(category: str, age: int) -> Decimal:
    """Return age-based risk multiplier for age-sensitive insurance lines."""
    if category not in (InsuranceCategory.LIFE, InsuranceCategory.HEALTH, InsuranceCategory.TRAVEL):
        return Decimal("1.00")
    for low, high, factor in AGE_RISK_TIERS:
        if low <= age <= high:
            return factor
    return Decimal("1.00")


def calculate_premium(
    *,
    product: InsuranceProduct,
    coverage_amount: Decimal,
    duration_months: int = 12,
    applicant_age: int = 30,
    discount_percent: Decimal = Decimal("0.00"),
    additional_coverage_amount: Decimal = Decimal("0.00"),
    installment_frequency: str = PaymentFrequency.ANNUAL,
    customer=None,
    calculated_by=None,
    save_record: bool = True,
) -> PremiumCalculation:
    """
    Calculate itemized local premium estimate using configurable product rules.
    Formula:
      base_premium = coverage_amount * (base_rate_percent / 100) * (duration_months / 12)
      age_adjustment = base_premium * (age_risk_factor - 1)
      subtotal = base_premium + age_adjustment + additional_coverage_amount
      discount_amount = subtotal * (discount_percent / 100)
      taxable = subtotal - discount_amount
      tax_amount = taxable * (tax_rate_percent / 100)
      total_premium = taxable + tax_amount
    """
    q2 = Decimal("0.01")
    duration_factor = Decimal(duration_months) / Decimal("12")
    base_premium = (coverage_amount * (product.base_rate_percent / Decimal("100")) * duration_factor).quantize(q2, rounding=ROUND_HALF_UP)

    risk_factor = get_age_risk_factor(product.category, applicant_age)
    age_adjustment = (base_premium * (risk_factor - Decimal("1.00"))).quantize(q2, rounding=ROUND_HALF_UP)

    rider_cost = (additional_coverage_amount * Decimal("0.02") * duration_factor).quantize(q2, rounding=ROUND_HALF_UP)
    subtotal = base_premium + age_adjustment + rider_cost

    # Multi-year loyalty discount if duration >= 24 months and no explicit discount override
    effective_discount_pct = discount_percent
    if duration_months >= 24 and effective_discount_pct == Decimal("0.00"):
        effective_discount_pct = Decimal("5.00")

    discount_amount = (subtotal * (effective_discount_pct / Decimal("100"))).quantize(q2, rounding=ROUND_HALF_UP)
    taxable = max(Decimal("0.00"), subtotal - discount_amount)
    tax_amount = (taxable * (product.tax_rate_percent / Decimal("100"))).quantize(q2, rounding=ROUND_HALF_UP)
    total_premium = (taxable + tax_amount).quantize(q2, rounding=ROUND_HALF_UP)

    freq_per_year = FREQUENCY_DIVISORS.get(installment_frequency, 1)
    installment_count = max(1, int((duration_months / 12) * freq_per_year))
    installment_amount = (total_premium / Decimal(installment_count)).quantize(q2, rounding=ROUND_HALF_UP)

    rules_applied = {
        "base_rate_percent": str(product.base_rate_percent),
        "age_risk_factor": str(risk_factor),
        "effective_discount_percent": str(effective_discount_pct),
        "tax_rate_percent": str(product.tax_rate_percent),
        "rider_rate_percent": "2.00",
    }

    calc = PremiumCalculation(
        product=product,
        customer=customer,
        calculated_by=calculated_by if (calculated_by and getattr(calculated_by, "is_authenticated", False)) else None,
        coverage_amount=coverage_amount,
        duration_months=duration_months,
        applicant_age=applicant_age,
        risk_factor=risk_factor,
        discount_percent=effective_discount_pct,
        additional_coverage_amount=additional_coverage_amount,
        base_premium=base_premium,
        age_adjustment=age_adjustment,
        discount_amount=discount_amount,
        tax_amount=tax_amount,
        total_premium=total_premium,
        installment_frequency=installment_frequency,
        installment_count=installment_count,
        installment_amount=installment_amount,
        rules_applied=rules_applied,
        disclaimer_text=LOCAL_ESTIMATE_DISCLAIMER,
    )
    if save_record:
        calc.save()
    return calc


def compare_product_premiums(
    *,
    products,
    coverage_amount: Decimal,
    duration_months: int = 12,
    applicant_age: int = 30,
) -> list[PremiumCalculation]:
    """Compare estimated premiums across multiple products without persisting records."""
    return [
        calculate_premium(
            product=prod,
            coverage_amount=coverage_amount,
            duration_months=duration_months,
            applicant_age=applicant_age,
            save_record=False,
        )
        for prod in products
    ]
