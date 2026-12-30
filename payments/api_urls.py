"""API URLs for payments."""
from rest_framework.routers import DefaultRouter
from payments.views import CommissionViewSet, PaymentRecordViewSet, RefundRecordViewSet

router = DefaultRouter()
router.register("records", PaymentRecordViewSet, basename="payment")
router.register("refunds", RefundRecordViewSet, basename="refund")
router.register("commissions", CommissionViewSet, basename="commission")

urlpatterns = router.urls
