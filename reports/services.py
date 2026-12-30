"""Internal Financial and Business Reporting Engine (CSV, Excel, PDF)."""
import csv
import io
import openpyxl
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from claims.models import Claim
from customers.models import Customer
from payments.models import Commission, PaymentRecord
from policies.models import InsurancePolicy
from renewals.models import Renewal


REPORT_DEFINITIONS = {
    "policies": "Insurance Policies Report",
    "customers": "Registered Customers Report",
    "claims": "Claims Processing Report",
    "payments": "Simulated Payment Ledger Report",
    "commissions": "Agent Commission Report",
    "renewals": "Policy Renewals Report",
}


def get_report_rows(report_type: str) -> tuple[list[str], list[list[str]]]:
    """Fetch headers and stringified rows for the requested report type."""
    if report_type == "policies":
        headers = ["Policy Number", "Customer", "Product", "Status", "Coverage", "Total Premium", "Start Date", "End Date"]
        rows = [
            [p.policy_number, p.customer.full_name, p.product.name, p.status, str(p.coverage_amount), str(p.total_premium), str(p.start_date), str(p.end_date)]
            for p in InsurancePolicy.objects.select_related("customer", "product").all()
        ]
        return headers, rows
    if report_type == "customers":
        headers = ["Customer Number", "Full Name", "Email", "Phone", "City", "Verification"]
        rows = [
            [c.customer_number, c.full_name, c.email, c.phone, c.city, c.verification_status]
            for c in Customer.objects.all()
        ]
        return headers, rows
    if report_type == "claims":
        headers = ["Claim Number", "Policy", "Customer", "Claimed", "Approved", "Settled", "Status"]
        rows = [
            [c.claim_number, c.policy.policy_number, c.customer.full_name, str(c.claimed_amount), str(c.approved_amount), str(c.settled_amount), c.status]
            for c in Claim.objects.select_related("policy", "customer").all()
        ]
        return headers, rows
    if report_type == "payments":
        headers = ["Receipt Number", "Policy", "Customer", "Amount", "Method", "Status", "Reconciled"]
        rows = [
            [p.receipt_number, p.policy.policy_number, p.customer.full_name, str(p.amount), p.payment_method, p.status, str(p.reconciled)]
            for p in PaymentRecord.objects.select_related("policy", "customer").all()
        ]
        return headers, rows
    if report_type == "commissions":
        headers = ["Agent Code", "Policy", "Rate (%)", "Commission Amount", "Status"]
        rows = [
            [c.agent.agent_code, c.policy.policy_number, str(c.commission_rate), str(c.commission_amount), c.status]
            for c in Commission.objects.select_related("agent", "policy").all()
        ]
        return headers, rows
    if report_type == "renewals":
        headers = ["Policy", "Prev End Date", "New End Date", "Renewal Premium", "Status"]
        rows = [
            [r.policy.policy_number, str(r.previous_end_date), str(r.new_end_date), str(r.renewal_premium), r.status]
            for r in Renewal.objects.select_related("policy").all()
        ]
        return headers, rows
    raise ValueError(f"Unsupported report type: {report_type}")


def export_csv_bytes(report_type: str) -> bytes:
    headers, rows = get_report_rows(report_type)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def export_excel_bytes(report_type: str) -> bytes:
    headers, rows = get_report_rows(report_type)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = report_type.capitalize()
    ws.append(headers)
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_pdf_bytes(report_type: str) -> bytes:
    headers, rows = get_report_rows(report_type)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    width, height = letter
    y = height - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, f"InsureFlow - {REPORT_DEFINITIONS.get(report_type, report_type)}")
    y -= 25
    c.setFont("Helvetica-Bold", 9)
    c.drawString(40, y, " | ".join(headers))
    y -= 15
    c.setFont("Helvetica", 8)
    for row in rows[:40]:
        c.drawString(40, y, " | ".join(row)[:110])
        y -= 13
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()
    return buf.getvalue()
