"""Tests for Document Management module."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from documents.models import DocumentCategory
from documents.services import get_documents_for_user, upload_document


@pytest.mark.django_db
class TestDocumentsModule:
    def test_upload_document_and_checksum(self, settings, tmp_path):
        settings.MEDIA_ROOT = tmp_path
        staff = User.objects.create_user(username="doc_stf", email="ds@ex.com", password="Password123!", role=UserRole.STAFF)
        cust = User.objects.create_user(username="doc_cust", email="dc@ex.com", password="Password123!", role=UserRole.CUSTOMER)
        f = SimpleUploadedFile("policy_terms.pdf", b"%PDF-1.4 sample content", content_type="application/pdf")
        doc = upload_document(
            file_obj=f,
            title="Policy Terms PDF",
            category=DocumentCategory.POLICY,
            uploaded_by=staff,
            is_confidential=True,
        )
        assert len(doc.checksum_sha256) == 64
        assert doc.file_size_bytes > 0
        assert get_documents_for_user(staff).count() == 1
        assert get_documents_for_user(cust).count() == 0

    def test_document_views_and_api(self, client):
        staff = User.objects.create_user(username="doc_v", email="dv@ex.com", password="Password123!", role=UserRole.STAFF)
        client.force_login(staff)
        assert client.get(reverse("documents:list")).status_code == 200
        api = APIClient()
        api.force_authenticate(user=staff)
        assert api.get("/api/v1/documents/").status_code == 200
