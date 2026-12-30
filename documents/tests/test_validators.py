"""Tests for document integrity verification and duplicate detection."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from documents.models import DocumentCategory
from documents.services import upload_document
from documents.validators import find_duplicate_documents, verify_document_integrity


@pytest.mark.django_db
def test_document_integrity_and_duplicates(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    f = SimpleUploadedFile("contract.pdf", b"%PDF-1.4 deterministic bytes")
    doc = upload_document(file_obj=f, title="Contract", category=DocumentCategory.POLICY)
    assert verify_document_integrity(doc) is True
    assert find_duplicate_documents(doc.checksum_sha256).count() == 1
