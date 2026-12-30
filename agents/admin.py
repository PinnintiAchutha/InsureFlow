"""Django Admin for agents."""
from django.contrib import admin
from agents.models import Agent


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("agent_code", "user", "license_number", "territory", "commission_rate", "is_active_agent")
    list_filter = ("territory", "is_active_agent")
    search_fields = ("agent_code", "license_number", "user__username")
