"""Web and API views for Financial and Business Reports."""
from django.http import HttpResponse
from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from core.permissions import IsAdminOrStaff, role_required
from reports.services import (
    REPORT_DEFINITIONS,
    export_csv_bytes,
    export_excel_bytes,
    export_pdf_bytes,
    get_report_rows,
)


@role_required("ADMIN", "STAFF")
def reports_index_view(request):
    return render(request, "reports/index.html", {"report_types": REPORT_DEFINITIONS})


@role_required("ADMIN", "STAFF")
def report_export_view(request, report_type: str, fmt: str):
    if fmt == "csv":
        data = export_csv_bytes(report_type)
        resp = HttpResponse(data, content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="insureflow_{report_type}.csv"'
        return resp
    if fmt == "xlsx":
        data = export_excel_bytes(report_type)
        resp = HttpResponse(
            data,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        resp["Content-Disposition"] = f'attachment; filename="insureflow_{report_type}.xlsx"'
        return resp
    if fmt == "pdf":
        data = export_pdf_bytes(report_type)
        resp = HttpResponse(data, content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="insureflow_{report_type}.pdf"'
        return resp
    return HttpResponse("Unsupported format", status=400)


class ReportDataAPIView(APIView):
    permission_classes = [IsAdminOrStaff]

    def get(self, request, report_type: str):
        headers, rows = get_report_rows(report_type)
        return Response({"report_type": report_type, "headers": headers, "rows": rows})
