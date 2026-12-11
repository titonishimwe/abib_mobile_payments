from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .forms import PaymentForm
from .models import Payment, PaymentEvent

from apps.payments.services.payment_service import (
    initiate_mobile_money_payment,
)

from apps.payments.services.exceptions import (
    FlutterwaveError,
)


def payment_form(request):

    if request.method == "POST":
        form = PaymentForm(request.POST)

        if form.is_valid():

            payment = Payment.objects.create(
                customer_name=form.cleaned_data["customer_name"],
                customer_email=form.cleaned_data["customer_email"],
                phone_number=form.cleaned_data["phone_number"],
                provider=form.cleaned_data["provider"],
                amount=form.cleaned_data["amount"],
                currency="RWF",
                status=Payment.Status.PENDING,
            )

            PaymentEvent.objects.create(
                payment=payment,
                event_type=PaymentEvent.EventType.PAYMENT_CREATED,
                message="Payment created through the customer payment form.",
                payload={
                    "source": "customer_form",
                    "provider": payment.provider,
                    "currency": payment.currency,
                },
            )

            if payment.provider == Payment.Provider.MTN:
                try:
                    initiate_mobile_money_payment(payment)

                    messages.success(
                        request,
                        "Your MTN payment request was sent. "
                        "Please follow the authorization instructions."
                    )

                except FlutterwaveError:
                    messages.warning(
                        request,
                        "We could not confirm the payment initiation. "
                        "Check the payment status before trying again."
                    )

            else:
                messages.info(
                    request,
                    "Airtel initiation will be configured in Lesson 10."
                )

            return redirect(
                "payments:payment_status",
                reference=payment.reference
            )

    else:
        form = PaymentForm()

    return render(
        request,
        "payments/payment_form.html",
        {"form": form},
    )


def payment_status(request, reference):

    payment = get_object_or_404(
        Payment,
        reference=reference,
    )

    return render(
        request,
        "payments/payment_status.html",
        {"payment": payment},
    )