"""Web URLs for reports."""
from django.urls import path
from reports import views

app_name = "reports"

urlpatterns = [
    path("", views.reports_index_view, name="index"),
    path("export/<str:report_type>/<str:fmt>/", views.report_export_view, name="export"),
]
