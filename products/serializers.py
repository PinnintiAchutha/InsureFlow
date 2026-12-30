"""DRF Serializers for Insurance Products."""
from rest_framework import serializers
from products.models import InsuranceProduct


class InsuranceProductSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = InsuranceProduct
        fields = [
            "id",
            "code",
            "name",
            "category",
            "category_display",
            "description",
            "base_rate_percent",
            "min_coverage",
            "max_coverage",
            "min_duration_months",
            "max_duration_months",
            "min_age",
            "max_age",
            "default_deductible",
            "tax_rate_percent",
            "commission_rate_percent",
            "features",
            "is_active",
            "created_at",
        ]
