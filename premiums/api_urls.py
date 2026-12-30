"""API URLs for premiums."""
from django.urls import path
from rest_framework.routers import DefaultRouter
from premiums import views

router = DefaultRouter()
router.register("history", views.PremiumCalculationViewSet, basename="premium-history")

urlpatterns = [
    path("calculate/", views.CalculatePremiumAPIView.as_view(), name="api-premium-calculate"),
] + router.urls
