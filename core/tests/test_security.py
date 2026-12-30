"""Tests for core security masking helpers."""
from core.security import mask_email, mask_phone


def test_masking_helpers():
    assert mask_email("alice@example.com") == "a***e@example.com"
    assert mask_email("ab@ex.com") == "a*@ex.com"
    assert mask_phone("555-123-4567") == "***-***-4567"
    assert mask_phone("12") == "****"
