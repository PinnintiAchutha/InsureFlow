"""Web URLs for underwriting."""
from django.urls import path
from underwriting import views

app_name = "underwriting"

urlpatterns = [
    path("", views.underwriting_dashboard_view, name="dashboard"),
    path("<int:pk>/decide/", views.underwriting_decide_view, name="decide"),
]
