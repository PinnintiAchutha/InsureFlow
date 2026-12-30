"""Django Admin for payments."""
from django.contrib import admin
from payments.models import Commission, PaymentRecord, RefundRecord


@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = ("receipt_number", "policy", "customer", "amount", "payment_method", "status", "reconciled")
    list_filter = ("status", "reconciled", "payment_method")


admin.site.register(RefundRecord)
admin.site.register(Commission)
