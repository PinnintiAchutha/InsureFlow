"""Forms for InsuranceProduct."""
from django import forms
from products.models import InsuranceProduct


class InsuranceProductForm(forms.ModelForm):
    class Meta:
        model = InsuranceProduct
        fields = [
            "code",
            "name",
            "category",
            "description",
            "base_rate_percent",
            "min_coverage",
            "max_coverage",
            "min_duration_months",
            "max_duration_months",
            "min_age",
            "max_age",
            "default_deductible",
            "tax_rate_percent",
            "commission_rate_percent",
            "is_active",
        ]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "base_rate_percent": forms.NumberInput(attrs={"class": "form-control", "step": "0.001"}),
            "min_coverage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "max_coverage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "min_duration_months": forms.NumberInput(attrs={"class": "form-control"}),
            "max_duration_months": forms.NumberInput(attrs={"class": "form-control"}),
            "min_age": forms.NumberInput(attrs={"class": "form-control"}),
            "max_age": forms.NumberInput(attrs={"class": "form-control"}),
            "default_deductible": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "tax_rate_percent": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "commission_rate_percent": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
