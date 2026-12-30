"""Forms for Claims Management."""
from django import forms
from claims.models import Claim, ClaimDocument


class ClaimForm(forms.ModelForm):
    class Meta:
        model = Claim
        fields = ["policy", "incident_date", "incident_location", "claim_type", "claimed_amount", "description"]
        widgets = {
            "policy": forms.Select(attrs={"class": "form-select"}),
            "incident_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "incident_location": forms.TextInput(attrs={"class": "form-control"}),
            "claim_type": forms.TextInput(attrs={"class": "form-control"}),
            "claimed_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ClaimDocumentForm(forms.ModelForm):
    class Meta:
        model = ClaimDocument
        fields = ["title", "document_type", "file", "notes"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "document_type": forms.TextInput(attrs={"class": "form-control"}),
            "file": forms.FileInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
