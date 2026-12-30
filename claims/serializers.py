"""DRF Serializers for Claims Management."""
from rest_framework import serializers
from claims.models import Claim, ClaimDocument, ClaimHistory


class ClaimDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClaimDocument
        fields = ["id", "title", "document_type", "file", "notes", "created_at"]


class ClaimHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ClaimHistory
        fields = ["id", "previous_status", "new_status", "notes", "created_at"]


class ClaimSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source="policy.policy_number", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    documents = ClaimDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Claim
        fields = [
            "id",
            "claim_number",
            "policy",
            "policy_number",
            "customer",
            "customer_name",
            "incident_date",
            "incident_location",
            "claim_type",
            "description",
            "claimed_amount",
            "approved_amount",
            "settled_amount",
            "status",
            "investigation_notes",
            "rejection_reason",
            "settled_at",
            "documents",
            "created_at",
        ]
        read_only_fields = ["id", "claim_number", "customer", "status", "approved_amount", "settled_amount", "settled_at", "created_at"]
