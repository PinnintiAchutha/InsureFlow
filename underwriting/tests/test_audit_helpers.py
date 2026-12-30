"""Tests for underwriting queue summary."""
import pytest
from underwriting.audit_helpers import get_underwriting_queue_summary


@pytest.mark.django_db
def test_underwriting_queue_summary_empty():
    summary = get_underwriting_queue_summary()
    assert summary["pending"] == 0
    assert summary["approved"] == 0
