"""Parameterized matrix tests for Premium Engine and Underwriting Risk Scoring."""
from decimal import Decimal
import pytest
from policies.models import PaymentFrequency
from premiums.services import calculate_premium, get_age_risk_factor
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products
from underwriting.models import RiskCategory
from underwriting.services import classify_risk_score


@pytest.mark.django_db
@pytest.mark.parametrize("category", list(InsuranceCategory.values))
@pytest.mark.parametrize("age", [20, 30, 50, 68])
@pytest.mark.parametrize("freq", list(PaymentFrequency.values))
def test_premium_calculation_matrix(category, age, freq):
    seed_default_products()
    prod = InsuranceProduct.objects.get(category=category)
    calc = calculate_premium(
        product=prod,
        coverage_amount=Decimal("100000.00"),
        duration_months=12,
        applicant_age=age,
        installment_frequency=freq,
        save_record=False,
    )
    assert calc.total_premium > Decimal("0.00")
    assert calc.installment_amount > Decimal("0.00")
    assert calc.risk_factor == get_age_risk_factor(category, age)


@pytest.mark.parametrize(
    "score,expected",
    [
        (0, RiskCategory.LOW),
        (10, RiskCategory.LOW),
        (24, RiskCategory.LOW),
        (25, RiskCategory.MODERATE),
        (40, RiskCategory.MODERATE),
        (54, RiskCategory.MODERATE),
        (55, RiskCategory.HIGH),
        (70, RiskCategory.HIGH),
        (79, RiskCategory.HIGH),
        (80, RiskCategory.CRITICAL),
        (95, RiskCategory.CRITICAL),
        (100, RiskCategory.CRITICAL),
    ],
)
def test_underwriting_score_classification_boundaries(score, expected):
    assert classify_risk_score(score) == expected
