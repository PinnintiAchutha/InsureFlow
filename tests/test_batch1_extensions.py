"""Tests for claims selectors, premium rule presets, and local ML underwriting scorer."""
from decimal import Decimal
import pytest
from claims.selectors import get_claims_summary_by_status, get_open_claims_with_details
from premiums.rules import get_deductible_discount_percent, get_multi_policy_bundle_discount
from underwriting.ml_scorer import predict_high_risk_probability


@pytest.mark.django_db
def test_claims_selectors_and_rules():
    assert get_open_claims_with_details().count() == 0
    assert get_claims_summary_by_status() == {}
    assert get_deductible_discount_percent(Decimal("2500.00")) == Decimal("10.00")
    assert get_deductible_discount_percent(Decimal("250.00")) == Decimal("0.00")
    assert get_multi_policy_bundle_discount(3) == Decimal("12.00")
    assert get_multi_policy_bundle_discount(0) == Decimal("0.00")

    low_prob = predict_high_risk_probability(age=32, coverage_to_income_ratio=2.5, prior_claims=0, high_risk_flag=0)
    high_prob = predict_high_risk_probability(age=66, coverage_to_income_ratio=16.0, prior_claims=3, high_risk_flag=1)
    assert 0.0 <= low_prob < high_prob <= 1.0
