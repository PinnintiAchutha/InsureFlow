"""Django Admin for premiums."""
from django.contrib import admin
from premiums.models import PremiumCalculation


@admin.register(PremiumCalculation)
class PremiumCalculationAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "coverage_amount", "duration_months", "total_premium", "installment_frequency", "created_at")
    list_filter = ("product", "installment_frequency")
