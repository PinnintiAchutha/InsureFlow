"""API URLs for renewals."""
from rest_framework.routers import DefaultRouter
from renewals.views import RenewalViewSet

router = DefaultRouter()
router.register("", RenewalViewSet, basename="renewal")

urlpatterns = router.urls
