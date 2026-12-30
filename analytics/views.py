"""Web and API views for Insurance Analytics."""
import json
from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from analytics.services import (
    forecast_revenue_linear,
    get_monthly_revenue_dataframe,
    get_portfolio_kpis,
)
from core.permissions import IsAdminOrStaff, role_required


@role_required("ADMIN", "STAFF", "AGENT")
def analytics_dashboard_view(request):
    kpis = get_portfolio_kpis()
    rev_df = get_monthly_revenue_dataframe()
    forecast = forecast_revenue_linear(months_ahead=3)

    category_labels = [row["product__category"] for row in kpis["by_category"]]
    category_counts = [row["count"] for row in kpis["by_category"]]
    month_labels = rev_df["month"].tolist() if not rev_df.empty else []
    month_values = rev_df["revenue"].tolist() if not rev_df.empty else []

    return render(
        request,
        "analytics/dashboard.html",
        {
            "kpis": kpis,
            "forecast": forecast,
            "category_labels_json": json.dumps(category_labels),
            "category_counts_json": json.dumps(category_counts),
            "month_labels_json": json.dumps(month_labels),
            "month_values_json": json.dumps(month_values),
        },
    )


class PortfolioAnalyticsAPIView(APIView):
    permission_classes = [IsAdminOrStaff]

    def get(self, request):
        return Response(
            {
                "kpis": get_portfolio_kpis(),
                "forecast": forecast_revenue_linear(months_ahead=3),
            }
        )
