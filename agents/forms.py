"""Forms for Agent management."""
from django import forms
from agents.models import Agent


class AgentForm(forms.ModelForm):
    class Meta:
        model = Agent
        fields = [
            "license_number",
            "license_expiry",
            "agency_name",
            "territory",
            "commission_rate",
            "is_active_agent",
            "notes",
        ]
        widgets = {
            "license_number": forms.TextInput(attrs={"class": "form-control"}),
            "license_expiry": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "agency_name": forms.TextInput(attrs={"class": "form-control"}),
            "territory": forms.TextInput(attrs={"class": "form-control"}),
            "commission_rate": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "is_active_agent": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
