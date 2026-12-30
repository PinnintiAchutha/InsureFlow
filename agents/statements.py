"""Agent commission statement CSV exporter."""
import csv
import io
from agents.models import Agent
from payments.models import Commission


def export_agent_commission_csv(agent: Agent) -> bytes:
    """Export an agent's commission ledger as UTF-8 CSV bytes."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Policy Number", "Rate (%)", "Amount", "Status", "Created At"])
    for comm in Commission.objects.filter(agent=agent).select_related("policy"):
        writer.writerow([
            comm.policy.policy_number,
            str(comm.commission_rate),
            str(comm.commission_amount),
            comm.status,
            comm.created_at.isoformat(),
        ])
    return buf.getvalue().encode("utf-8")
