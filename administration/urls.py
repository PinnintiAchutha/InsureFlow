"""Web URLs for administration."""
from django.urls import path
from administration import views

app_name = "administration"

urlpatterns = [
    path("", views.admin_dashboard_view, name="dashboard"),
    path("backup/", views.trigger_backup_view, name="backup"),
]
