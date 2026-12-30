"""API URLs for authentication."""
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from authentication import views

router = DefaultRouter()
router.register("users", views.UserViewSet, basename="user")

urlpatterns = [
    path("register/", views.RegisterAPIView.as_view(), name="api-register"),
    path("me/", views.MeAPIView.as_view(), name="api-me"),
    path("token/", TokenObtainPairView.as_view(), name="api-token-obtain"),
    path("token/refresh/", TokenRefreshView.as_view(), name="api-token-refresh"),
    path("password-reset/", views.LocalPasswordResetRequestAPIView.as_view(), name="api-password-reset"),
    path("password-reset/confirm/", views.LocalPasswordResetConfirmAPIView.as_view(), name="api-password-reset-confirm"),
] + router.urls
