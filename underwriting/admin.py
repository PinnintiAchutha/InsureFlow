"""Django Admin for underwriting."""
from django.contrib import admin
from underwriting.models import RiskAssessment, UnderwritingRecord


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = ("policy", "customer", "total_risk_score", "risk_category", "created_at")
    list_filter = ("risk_category",)


@admin.register(UnderwritingRecord)
class UnderwritingRecordAdmin(admin.ModelAdmin):
    list_display = ("policy", "decision", "reviewer", "reviewed_at")
    list_filter = ("decision",)
