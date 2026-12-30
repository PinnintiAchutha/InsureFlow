"""Forms for staff management."""
from django import forms
from staff.models import Staff


class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ["employee_id", "department", "designation", "hire_date", "supervisor", "is_active_staff", "notes"]
        widgets = {
            "employee_id": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "designation": forms.TextInput(attrs={"class": "form-control"}),
            "hire_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "supervisor": forms.Select(attrs={"class": "form-select"}),
            "is_active_staff": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
