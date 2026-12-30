"""Tests for underwriting scoring weights."""
from underwriting.scoring_weights import DEFAULT_UNDERWRITING_WEIGHTS, validate_weight_sum


def test_default_underwriting_weights_sum_to_100():
    assert validate_weight_sum(DEFAULT_UNDERWRITING_WEIGHTS) is True
    assert validate_weight_sum({"a": 50, "b": 40}) is False
