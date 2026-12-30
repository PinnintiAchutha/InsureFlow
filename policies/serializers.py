"""DRF Serializers for Insurance Policies."""
from rest_framework import serializers
from policies.models import InsurancePolicy, PolicyCoverage, PolicyHistory


class PolicyCoverageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyCoverage
        fields = ["id", "coverage_name", "coverage_limit", "additional_premium", "description", "is_included"]


class PolicyHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(source="changed_by.username", read_only=True, default="System")

    class Meta:
        model = PolicyHistory
        fields = ["id", "previous_status", "new_status", "change_summary", "changed_by_username", "created_at"]


class InsurancePolicySerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    coverages = PolicyCoverageSerializer(many=True, read_only=True)

    class Meta:
        model = InsurancePolicy
        fields = [
            "id",
            "policy_number",
            "customer",
            "customer_name",
            "product",
            "product_name",
            "agent",
            "status",
            "coverage_amount",
            "deductible",
            "premium_amount",
            "tax_amount",
            "total_premium",
            "payment_frequency",
            "duration_months",
            "start_date",
            "end_date",
            "activated_at",
            "cancelled_at",
            "cancellation_reason",
            "terms_notes",
            "coverages",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "policy_number",
            "status",
            "premium_amount",
            "tax_amount",
            "total_premium",
            "end_date",
            "created_at",
        ]
