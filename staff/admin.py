"""Django Admin for staff."""
from django.contrib import admin
from staff.models import Staff


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "user", "department", "designation", "is_active_staff")
    list_filter = ("department", "is_active_staff")
    search_fields = ("employee_id", "user__username", "designation")
