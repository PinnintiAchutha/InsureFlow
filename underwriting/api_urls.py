"""API URLs for underwriting."""
from rest_framework.routers import DefaultRouter
from underwriting.views import UnderwritingRecordViewSet

router = DefaultRouter()
router.register("", UnderwritingRecordViewSet, basename="underwriting")

urlpatterns = router.urls
