"""API URLs for audit."""
from rest_framework.routers import DefaultRouter
from audit.views import AuditLogViewSet, UserActivityViewSet

router = DefaultRouter()
router.register("logs", AuditLogViewSet, basename="audit-log")
router.register("activities", UserActivityViewSet, basename="user-activity")

urlpatterns = router.urls
