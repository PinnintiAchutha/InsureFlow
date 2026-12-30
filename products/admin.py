"""Django Admin for products."""
from django.contrib import admin
from products.models import InsuranceProduct


@admin.register(InsuranceProduct)
class InsuranceProductAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "category", "base_rate_percent", "min_coverage", "max_coverage", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("code", "name")
