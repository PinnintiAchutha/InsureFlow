"""Django Admin configuration for authentication."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from authentication.models import LocalPasswordResetToken, User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_verified", "is_active", "date_joined")
    list_filter = ("role", "is_verified", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("InsureFlow Role & Preferences", {"fields": ("role", "phone_number", "is_verified", "preferred_theme")}),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "department", "job_title", "city", "country")
    search_fields = ("user__username", "department", "city")


@admin.register(LocalPasswordResetToken)
class LocalPasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "expires_at", "is_used", "created_at")
    list_filter = ("is_used",)
