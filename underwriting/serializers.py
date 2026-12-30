"""DRF Serializers for Underwriting and Risk Assessment."""
from rest_framework import serializers
from underwriting.models import RiskAssessment, UnderwritingRecord


class RiskAssessmentSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source="policy.policy_number", read_only=True)

    class Meta:
        model = RiskAssessment
        fields = [
            "id",
            "policy",
            "policy_number",
            "customer",
            "age_score",
            "coverage_ratio_score",
            "claims_history_score",
            "questionnaire_score",
            "total_risk_score",
            "risk_category",
            "questionnaire_responses",
            "assessment_notes",
            "disclaimer",
            "created_at",
        ]


class UnderwritingRecordSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source="policy.policy_number", read_only=True)
    risk_assessment = RiskAssessmentSerializer(read_only=True)

    class Meta:
        model = UnderwritingRecord
        fields = [
            "id",
            "policy",
            "policy_number",
            "risk_assessment",
            "reviewer",
            "decision",
            "decision_notes",
            "conditions",
            "reviewed_at",
            "created_at",
        ]
