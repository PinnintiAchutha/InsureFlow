"""API URLs for policies."""
from rest_framework.routers import DefaultRouter
from policies.views import InsurancePolicyViewSet

router = DefaultRouter()
router.register("", InsurancePolicyViewSet, basename="policy")

urlpatterns = router.urls
