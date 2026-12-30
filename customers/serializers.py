"""DRF Serializers for Customer management."""
from rest_framework import serializers
from customers.models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    assigned_agent_code = serializers.CharField(source="assigned_agent.agent_code", read_only=True, default=None)

    class Meta:
        model = Customer
        fields = [
            "id",
            "user",
            "customer_number",
            "full_name",
            "email",
            "phone",
            "date_of_birth",
            "gender",
            "national_id_masked",
            "occupation",
            "annual_income",
            "marital_status",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "country",
            "nominee_name",
            "nominee_relationship",
            "nominee_phone",
            "nominee_email",
            "verification_status",
            "assigned_agent",
            "assigned_agent_code",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "customer_number", "verification_status", "created_at"]
