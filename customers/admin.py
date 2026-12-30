"""Django Admin for customers."""
from django.contrib import admin
from customers.models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("customer_number", "full_name", "email", "phone", "city", "verification_status", "assigned_agent")
    list_filter = ("verification_status", "city", "country")
    search_fields = ("customer_number", "full_name", "email", "phone")
