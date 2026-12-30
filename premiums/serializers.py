"""DRF Serializers for Premium Calculation Engine."""
from rest_framework import serializers
from premiums.models import PremiumCalculation


class PremiumCalculationInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    coverage_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    duration_months = serializers.IntegerField(min_value=1, max_value=360, default=12)
    applicant_age = serializers.IntegerField(min_value=18, max_value=100, default=30)
    discount_percent = serializers.DecimalField(max_digits=5, decimal_places=2, default=0)
    additional_coverage_amount = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)
    installment_frequency = serializers.CharField(default="MONTHLY")


class PremiumCalculationSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = PremiumCalculation
        fields = [
            "id",
            "product",
            "product_name",
            "coverage_amount",
            "duration_months",
            "applicant_age",
            "risk_factor",
            "discount_percent",
            "additional_coverage_amount",
            "base_premium",
            "age_adjustment",
            "discount_amount",
            "tax_amount",
            "total_premium",
            "installment_frequency",
            "installment_count",
            "installment_amount",
            "rules_applied",
            "disclaimer_text",
            "created_at",
        ]
