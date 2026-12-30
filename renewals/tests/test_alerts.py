"""Tests for renewal alert digest builder."""
import pytest
from renewals.alerts import build_renewal_alert_digest


@pytest.mark.django_db
def test_renewal_alert_digest_empty():
    assert build_renewal_alert_digest() == []
