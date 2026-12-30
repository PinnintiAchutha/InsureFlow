"""API URLs for analytics."""
from django.urls import path
from analytics import views

urlpatterns = [
    path("portfolio/", views.PortfolioAnalyticsAPIView.as_view(), name="api-analytics-portfolio"),
]
