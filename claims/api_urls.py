"""API URLs for claims."""
from rest_framework.routers import DefaultRouter
from claims.views import ClaimViewSet

router = DefaultRouter()
router.register("", ClaimViewSet, basename="claim")

urlpatterns = router.urls
