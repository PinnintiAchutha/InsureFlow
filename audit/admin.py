"""Django Admin configuration for audit app."""
from django.contrib import admin
from audit.models import AuditLog, UserActivity


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "model_name", "object_id", "ip_address")
    list_filter = ("action", "model_name", "created_at")
    search_fields = ("object_id", "object_repr", "notes", "actor__username")
    readonly_fields = ("created_at", "updated_at")


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "activity_type", "description", "ip_address")
    list_filter = ("activity_type", "created_at")
    search_fields = ("user__username", "description")
    readonly_fields = ("created_at", "updated_at")
