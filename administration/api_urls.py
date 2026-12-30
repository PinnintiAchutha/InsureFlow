"""API URLs for administration."""
from django.urls import path
from administration import views

urlpatterns = [
    path("stats/", views.SystemStatsAPIView.as_view(), name="api-admin-stats"),
]
