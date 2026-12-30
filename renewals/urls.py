"""Web URLs for renewals."""
from django.urls import path
from renewals import views

app_name = "renewals"

urlpatterns = [
    path("", views.renewal_list_view, name="list"),
    path("scan/", views.renewal_scan_view, name="scan"),
    path("<int:pk>/process/", views.renewal_process_view, name="process"),
]
