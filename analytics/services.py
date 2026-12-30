"""Local Insurance Analytics and Forecasting Services (Pandas, NumPy, Scikit-learn)."""
from decimal import Decimal
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from django.db.models import Count, Sum
from agents.models import Agent
from claims.models import Claim, ClaimStatus
from customers.models import Customer
from payments.models import PaymentRecord, PaymentStatus
from policies.models import InsurancePolicy, PolicyStatus
from renewals.models import Renewal, RenewalStatus


def get_portfolio_kpis() -> dict:
    """Compute core portfolio KPIs across policies, customers, claims, renewals, and ledger."""
    total_policies = InsurancePolicy.objects.count()
    active_policies = InsurancePolicy.objects.filter(status=PolicyStatus.ACTIVE).count()
    expired_policies = InsurancePolicy.objects.filter(status=PolicyStatus.EXPIRED).count()
    total_customers = Customer.objects.count()

    total_claims = Claim.objects.count()
    approved_claims = Claim.objects.filter(status__in=[ClaimStatus.APPROVED, ClaimStatus.SETTLED]).count()
    claims_approval_rate = round((approved_claims / total_claims) * 100, 2) if total_claims else 0.0

    revenue_total = (
        PaymentRecord.objects.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).aggregate(
            total=Sum("amount")
        )["total"]
        or Decimal("0.00")
    )

    renewals_total = Renewal.objects.count()
    renewed_count = Renewal.objects.filter(status=RenewalStatus.RENEWED).count()

    by_category = list(
        InsurancePolicy.objects.values("product__category")
        .annotate(count=Count("id"), total_coverage=Sum("coverage_amount"))
        .order_by("product__category")
    )

    top_agents = list(
        Agent.objects.annotate(policy_count=Count("policies"))
        .values("agent_code", "user__username", "policy_count")
        .order_by("-policy_count")[:5]
    )

    return {
        "total_policies": total_policies,
        "active_policies": active_policies,
        "expired_policies": expired_policies,
        "total_customers": total_customers,
        "total_claims": total_claims,
        "approved_claims": approved_claims,
        "claims_approval_rate": claims_approval_rate,
        "revenue_total": float(revenue_total),
        "renewals_total": renewals_total,
        "renewed_count": renewed_count,
        "by_category": by_category,
        "top_agents": top_agents,
    }


def get_monthly_revenue_dataframe() -> pd.DataFrame:
    """Aggregate monthly simulated ledger revenue using Pandas."""
    rows = list(
        PaymentRecord.objects.filter(status__in=[PaymentStatus.COMPLETED, PaymentStatus.RECONCILED]).values(
            "created_at", "amount"
        )
    )
    if not rows:
        return pd.DataFrame(columns=["month", "revenue"])
    df = pd.DataFrame(rows)
    df["month"] = pd.to_datetime(df["created_at"]).dt.to_period("M").astype(str)
    df["amount"] = df["amount"].astype(float)
    grouped = df.groupby("month", as_index=False)["amount"].sum().rename(columns={"amount": "revenue"})
    return grouped.sort_values("month")


def forecast_revenue_linear(months_ahead: int = 3) -> list[dict]:
    """Local linear-regression revenue forecast using scikit-learn (zero external APIs)."""
    df = get_monthly_revenue_dataframe()
    if len(df) < 2:
        base = float(df["revenue"].iloc[0]) if len(df) == 1 else 0.0
        return [{"period_index": i + 1, "projected_revenue": round(base, 2)} for i in range(months_ahead)]

    x = np.arange(len(df)).reshape(-1, 1)
    y = df["revenue"].values
    model = LinearRegression()
    model.fit(x, y)
    future_x = np.arange(len(df), len(df) + months_ahead).reshape(-1, 1)
    preds = model.predict(future_x)
    return [
        {"period_index": int(len(df) + i + 1), "projected_revenue": round(max(0.0, float(p)), 2)}
        for i, p in enumerate(preds)
    ]
