"""Django Admin for policies."""
from django.contrib import admin
from policies.models import InsurancePolicy, PolicyCoverage, PolicyHistory


@admin.register(InsurancePolicy)
class InsurancePolicyAdmin(admin.ModelAdmin):
    list_display = ("policy_number", "customer", "product", "status", "coverage_amount", "total_premium", "start_date", "end_date")
    list_filter = ("status", "payment_frequency", "product")
    search_fields = ("policy_number", "customer__full_name")


admin.site.register(PolicyCoverage)
admin.site.register(PolicyHistory)
