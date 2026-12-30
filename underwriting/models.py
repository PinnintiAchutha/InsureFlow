"""Underwriting and Risk Assessment models for InsureFlow."""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from core.models import TimeStampedModel
from customers.models import Customer
from policies.models import InsurancePolicy


INTERNAL_ASSESSMENT_DISCLAIMER = (
    "Internal rule-based risk score for workflow triage only. "
    "Not a professional underwriting decision."
)


class RiskCategory(models.TextChoices):
    LOW = "LOW", "Low Risk"
    MODERATE = "MODERATE", "Moderate Risk"
    HIGH = "HIGH", "High Risk"
    CRITICAL = "CRITICAL", "Critical Risk"


class UnderwritingDecision(models.TextChoices):
    PENDING = "PENDING", "Pending Review"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    REFERRED = "REFERRED", "Referred to Senior Underwriter"


class RiskAssessment(TimeStampedModel):
    """Rule-based internal risk assessment for a policy and customer."""

    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="risk_assessments")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="risk_assessments")
    assessed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    age_score = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(30)])
    coverage_ratio_score = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(30)])
    claims_history_score = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(25)])
    questionnaire_score = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(15)])
    total_risk_score = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    risk_category = models.CharField(max_length=20, choices=RiskCategory.choices, default=RiskCategory.LOW, db_index=True)
    questionnaire_responses = models.JSONField(default=dict, blank=True)
    assessment_notes = models.TextField(blank=True)
    disclaimer = models.TextField(default=INTERNAL_ASSESSMENT_DISCLAIMER)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Risk {self.policy.policy_number}: {self.total_risk_score}/100 ({self.risk_category})"


class UnderwritingRecord(TimeStampedModel):
    """Underwriting review and approval/rejection workflow record."""

    policy = models.ForeignKey(InsurancePolicy, on_delete=models.CASCADE, related_name="underwriting_records")
    risk_assessment = models.ForeignKey(RiskAssessment, on_delete=models.CASCADE, related_name="underwriting_records")
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="underwriting_reviews",
    )
    decision = models.CharField(
        max_length=20,
        choices=UnderwritingDecision.choices,
        default=UnderwritingDecision.PENDING,
        db_index=True,
    )
    decision_notes = models.TextField(blank=True)
    conditions = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"UW {self.policy.policy_number} - {self.decision}"
