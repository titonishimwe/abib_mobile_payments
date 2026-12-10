from decimal import Decimal

from django import forms
from django.conf import settings

from .models import Payment
from .utils import (
    normalize_rwanda_phone,
    get_phone_provider_prefix,
)


class PaymentForm(forms.Form):

    customer_name = forms.CharField(
        max_length=150,
        label="Full name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your full name",
        }),
    )

    customer_email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your email address",
        }),
    )

    phone_number = forms.CharField(
        max_length=20,
        label="Mobile money phone number",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "078XXXXXXX",
        }),
    )

    provider = forms.ChoiceField(
        label="Mobile money provider",
        choices=Payment.Provider.choices,
        widget=forms.RadioSelect,
    )

    amount = forms.DecimalField(
        label="Amount (RWF)",
        max_digits=12,
        decimal_places=0,
        min_value=Decimal(str(settings.PAYMENT_MIN_AMOUNT)),
        max_value=Decimal(str(settings.PAYMENT_MAX_AMOUNT)),
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "Enter amount",
            "step": "1",
        }),
    )

    def clean_phone_number(self):
        phone = self.cleaned_data["phone_number"]

        try:
            return normalize_rwanda_phone(phone)
        except ValueError as error:
            raise forms.ValidationError(str(error))

    def clean(self):
        cleaned_data = super().clean()

        phone = cleaned_data.get("phone_number")
        provider = cleaned_data.get("provider")

        if phone and provider:
            prefix = get_phone_provider_prefix(phone)

            provider_prefixes = {
                Payment.Provider.MTN: ("078", "079"),
                Payment.Provider.AIRTEL: ("072", "073"),
            }

            allowed_prefixes = provider_prefixes.get(provider, ())

            if prefix not in allowed_prefixes:
                self.add_error(
                    "phone_number",
                    "The phone number prefix does not match "
                    "the selected provider.",
                )

        return cleaned_data