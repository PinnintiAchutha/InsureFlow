"""Forms for Premium Calculator."""
from decimal import Decimal
from django import forms
from policies.models import PaymentFrequency
from products.models import InsuranceProduct


class PremiumCalculatorForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=InsuranceProduct.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    coverage_amount = forms.DecimalField(
        min_value=Decimal("1000.00"),
        initial=Decimal("100000.00"),
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "500"}),
    )
    duration_months = forms.IntegerField(
        min_value=1,
        max_value=360,
        initial=12,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    applicant_age = forms.IntegerField(
        min_value=18,
        max_value=100,
        initial=32,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    additional_coverage_amount = forms.DecimalField(
        min_value=Decimal("0.00"),
        initial=Decimal("0.00"),
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "500"}),
    )
    discount_percent = forms.DecimalField(
        min_value=Decimal("0.00"),
        max_value=Decimal("30.00"),
        initial=Decimal("0.00"),
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.5"}),
    )
    installment_frequency = forms.ChoiceField(
        choices=PaymentFrequency.choices,
        initial=PaymentFrequency.MONTHLY,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
