from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .forms import PaymentForm
from .models import Payment, PaymentEvent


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

            messages.success(
                request,
                "Your payment request has been created successfully."
            )

            return redirect(
                "payments:payment_status",
                reference=payment.reference,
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