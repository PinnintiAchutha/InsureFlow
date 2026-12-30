"""Django Admin for renewals."""
from django.contrib import admin
from renewals.models import Renewal


@admin.register(Renewal)
class RenewalAdmin(admin.ModelAdmin):
    list_display = ("policy", "previous_end_date", "new_end_date", "renewal_premium", "status")
    list_filter = ("status",)
