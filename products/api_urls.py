"""API URLs for products."""
from rest_framework.routers import DefaultRouter
from products.views import InsuranceProductViewSet

router = DefaultRouter()
router.register("", InsuranceProductViewSet, basename="product")

urlpatterns = router.urls
