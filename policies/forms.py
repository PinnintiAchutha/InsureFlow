"""Forms for InsurancePolicy and PolicyCoverage."""
from django import forms
from policies.models import InsurancePolicy, PolicyCoverage


class InsurancePolicyForm(forms.ModelForm):
    class Meta:
        model = InsurancePolicy
        fields = [
            "customer",
            "product",
            "agent",
            "coverage_amount",
            "deductible",
            "duration_months",
            "start_date",
            "payment_frequency",
            "terms_notes",
        ]
        widgets = {
            "customer": forms.Select(attrs={"class": "form-select"}),
            "product": forms.Select(attrs={"class": "form-select"}),
            "agent": forms.Select(attrs={"class": "form-select"}),
            "coverage_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "deductible": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "duration_months": forms.NumberInput(attrs={"class": "form-control"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "payment_frequency": forms.Select(attrs={"class": "form-select"}),
            "terms_notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class PolicyCoverageForm(forms.ModelForm):
    class Meta:
        model = PolicyCoverage
        fields = ["coverage_name", "coverage_limit", "additional_premium", "description", "is_included"]
        widgets = {
            "coverage_name": forms.TextInput(attrs={"class": "form-control"}),
            "coverage_limit": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "additional_premium": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "is_included": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
