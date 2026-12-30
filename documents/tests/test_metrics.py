"""Tests for document storage metrics."""
import pytest
from documents.metrics import get_document_storage_metrics


@pytest.mark.django_db
def test_document_storage_metrics_empty():
    res = get_document_storage_metrics()
    assert res["total_bytes"] == 0
    assert res["by_category"] == []
