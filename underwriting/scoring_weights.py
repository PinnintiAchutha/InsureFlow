"""Configurable underwriting scoring weight presets."""

DEFAULT_UNDERWRITING_WEIGHTS = {
    "age_max": 30,
    "coverage_ratio_max": 30,
    "claims_history_max": 25,
    "questionnaire_max": 15,
}


def validate_weight_sum(weights: dict[str, int]) -> bool:
    """Ensure underwriting factor weights sum to 100."""
    return sum(weights.values()) == 100
