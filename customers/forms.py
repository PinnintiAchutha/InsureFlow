"""Forms for Customer management."""
from django import forms
from customers.models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "full_name",
            "email",
            "phone",
            "date_of_birth",
            "gender",
            "national_id_masked",
            "occupation",
            "annual_income",
            "marital_status",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "country",
            "nominee_name",
            "nominee_relationship",
            "nominee_phone",
            "nominee_email",
            "assigned_agent",
            "notes",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "national_id_masked": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. XXX-XX-1234"}),
            "occupation": forms.TextInput(attrs={"class": "form-control"}),
            "annual_income": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "marital_status": forms.Select(attrs={"class": "form-select"}),
            "address_line1": forms.TextInput(attrs={"class": "form-control"}),
            "address_line2": forms.TextInput(attrs={"class": "form-control"}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "state": forms.TextInput(attrs={"class": "form-control"}),
            "postal_code": forms.TextInput(attrs={"class": "form-control"}),
            "country": forms.TextInput(attrs={"class": "form-control"}),
            "nominee_name": forms.TextInput(attrs={"class": "form-control"}),
            "nominee_relationship": forms.TextInput(attrs={"class": "form-control"}),
            "nominee_phone": forms.TextInput(attrs={"class": "form-control"}),
            "nominee_email": forms.EmailInput(attrs={"class": "form-control"}),
            "assigned_agent": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
