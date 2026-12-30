"""Tests for ledger reconciliation ratio helper."""
import pytest
from reports.ledger_exports import get_ledger_reconciliation_ratio


@pytest.mark.django_db
def test_ledger_reconciliation_ratio_empty():
    assert get_ledger_reconciliation_ratio() == 0.0
