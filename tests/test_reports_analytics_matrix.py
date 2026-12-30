"""Parameterized matrix tests for Financial Reports (CSV, Excel, PDF) and Analytics."""
import pytest
from reports.services import REPORT_DEFINITIONS, export_csv_bytes, export_excel_bytes, export_pdf_bytes


@pytest.mark.django_db
@pytest.mark.parametrize("report_type", list(REPORT_DEFINITIONS.keys()))
@pytest.mark.parametrize("fmt", ["csv", "xlsx", "pdf"])
def test_all_report_types_and_formats(report_type, fmt):
    if fmt == "csv":
        data = export_csv_bytes(report_type)
        assert len(data) > 0
    elif fmt == "xlsx":
        data = export_excel_bytes(report_type)
        assert len(data) > 100
    else:
        data = export_pdf_bytes(report_type)
        assert data.startswith(b"%PDF")
