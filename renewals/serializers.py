"""DRF Serializers for Renewals."""
from rest_framework import serializers
from renewals.models import Renewal


class RenewalSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source="policy.policy_number", read_only=True)
    customer_name = serializers.CharField(source="policy.customer.full_name", read_only=True)

    class Meta:
        model = Renewal
        fields = [
            "id",
            "policy",
            "policy_number",
            "customer_name",
            "previous_end_date",
            "new_start_date",
            "new_end_date",
            "renewal_premium",
            "status",
            "reminder_sent_at",
            "renewed_at",
            "notes",
        ]
