"""Django Admin for claims."""
from django.contrib import admin
from claims.models import Claim, ClaimDocument, ClaimHistory


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ("claim_number", "policy", "customer", "claimed_amount", "approved_amount", "status", "incident_date")
    list_filter = ("status", "incident_date")
    search_fields = ("claim_number", "policy__policy_number", "customer__full_name")


admin.site.register(ClaimDocument)
admin.site.register(ClaimHistory)
