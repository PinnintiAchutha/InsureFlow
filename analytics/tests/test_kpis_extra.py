"""Tests for extra analytics KPIs."""
from decimal import Decimal
import pytest
from analytics.kpis_extra import get_total_active_sum_insured


@pytest.mark.django_db
def test_total_active_sum_insured_empty():
    assert get_total_active_sum_insured() == Decimal("0.00")
