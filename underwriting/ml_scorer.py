"""Local Scikit-learn statistical risk helper for underwriting triage (zero external APIs)."""
import numpy as np
from sklearn.linear_model import LogisticRegression


def train_local_risk_classifier():
    """
    Train a lightweight deterministic local LogisticRegression model on synthetic
    historical risk profiles for internal triage scoring support.
    Features: [age, coverage_to_income_ratio, prior_claims, high_risk_flag]
    """
    X = np.array(
        [
            [28, 2.0, 0, 0],
            [35, 4.0, 0, 0],
            [42, 5.0, 1, 0],
            [58, 12.0, 2, 1],
            [67, 18.0, 3, 1],
            [22, 10.0, 1, 1],
        ],
        dtype=float,
    )
    y = np.array([0, 0, 0, 1, 1, 1])
    clf = LogisticRegression()
    clf.fit(X, y)
    return clf


def predict_high_risk_probability(
    *,
    age: int,
    coverage_to_income_ratio: float,
    prior_claims: int,
    high_risk_flag: int = 0,
) -> float:
    """Return internal statistical probability (0.0 - 1.0) of elevated underwriting risk."""
    clf = train_local_risk_classifier()
    features = np.array([[age, coverage_to_income_ratio, prior_claims, high_risk_flag]], dtype=float)
    return round(float(clf.predict_proba(features)[0][1]), 4)
