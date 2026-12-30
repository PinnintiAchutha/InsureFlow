"""Django Admin for administration."""
from django.contrib import admin
from administration.models import SystemConfiguration


@admin.register(SystemConfiguration)
class SystemConfigurationAdmin(admin.ModelAdmin):
    list_display = ("key", "value", "value_type", "updated_at")
    search_fields = ("key", "description")
