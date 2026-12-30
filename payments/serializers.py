"""DRF Serializers for Payments, Refunds, and Commissions."""
from rest_framework import serializers
from payments.models import Commission, PaymentRecord, RefundRecord


class PaymentRecordSerializer(serializers.ModelSerializer):
    policy_number = serializers.CharField(source="policy.policy_number", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)

    class Meta:
        model = PaymentRecord
        fields = [
            "id",
            "receipt_number",
            "policy",
            "policy_number",
            "customer",
            "customer_name",
            "amount",
            "payment_method",
            "status",
            "due_date",
            "paid_at",
            "installment_number",
            "reconciled",
            "reconciled_at",
            "notes",
            "ledger_disclaimer",
            "created_at",
        ]
        read_only_fields = ["id", "receipt_number", "customer", "status", "reconciled", "ledger_disclaimer", "created_at"]


class RefundRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = RefundRecord
        fields = ["id", "refund_number", "payment", "policy", "amount", "reason", "processed_at"]


class CommissionSerializer(serializers.ModelSerializer):
    agent_code = serializers.CharField(source="agent.agent_code", read_only=True)

    class Meta:
        model = Commission
        fields = ["id", "agent", "agent_code", "policy", "payment", "commission_rate", "commission_amount", "status", "paid_at"]
