"""API URLs for reports."""
from django.urls import path
from reports import views

urlpatterns = [
    path("<str:report_type>/", views.ReportDataAPIView.as_view(), name="api-report-data"),
]
