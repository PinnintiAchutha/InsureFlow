"""DRF Serializers for Document Management."""
from rest_framework import serializers
from documents.models import Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "category",
            "file",
            "customer",
            "policy",
            "claim",
            "file_size_bytes",
            "checksum_sha256",
            "is_confidential",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "file_size_bytes", "checksum_sha256", "created_at"]
