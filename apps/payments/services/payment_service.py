from decimal import Decimal

from django.db import transaction

from apps.payments.models import Payment, PaymentEvent

from .exceptions import (
    FlutterwaveAPIError,
    FlutterwaveConnectionError,
    FlutterwaveTimeoutError,
)
from .flutterwave_client import FlutterwaveClient


def initiate_mobile_money_payment(payment):
    """
    Initiate a Rwanda Mobile Money payment through Flutterwave.
    """

    if payment.status != Payment.Status.PENDING:
        raise ValueError(
            "Only pending payments can be initiated."
        )

    if payment.currency != "RWF":
        raise ValueError(
            "Rwanda Mobile Money payments must use RWF."
        )

    # payment.amount is a Decimal when loaded from the database, but a
    # str if it was assigned as text and not reloaded (e.g. "1500.00").
    # Decimal(str(...)) handles both.
    amount_decimal = Decimal(str(payment.amount))

    if amount_decimal != amount_decimal.to_integral_value():
        raise ValueError(
            "RWF payment amounts must be whole numbers."
        )

    # RWF has no minor units, so the API expects a whole number.
    amount = int(amount_decimal)

    # Build the request from the saved database record.
    payload = {
        "amount": amount,
        "currency": payment.currency,
        "email": payment.customer_email,
        "tx_ref": payment.reference,
        "order_id": payment.order_id,
        "phone_number": payment.phone_number,
        "fullname": payment.customer_name,
    }

    # Record the initiation attempt without storing credentials.
    PaymentEvent.objects.create(
        payment=payment,
        event_type=PaymentEvent.EventType.INITIATION_REQUEST,
        message="Rwanda Mobile Money initiation request prepared.",
        payload={
            "tx_ref": payment.reference,
            "order_id": payment.order_id,
            "amount": amount,
            "currency": payment.currency,
            "provider": payment.provider,
        },
    )

    client = FlutterwaveClient()

    try:
        response = client.post(
            "charges?type=mobile_money_rwanda",
            payload,
        )

    except FlutterwaveTimeoutError:
        PaymentEvent.objects.create(
            payment=payment,
            event_type=PaymentEvent.EventType.ERROR,
            message=(
                "Flutterwave request timed out. "
                "Payment outcome is uncertain."
            ),
            payload={"reason": "timeout"},
        )

        # Do not mark FAILED. Flutterwave may have received the request.
        raise

    except FlutterwaveConnectionError:
        PaymentEvent.objects.create(
            payment=payment,
            event_type=PaymentEvent.EventType.ERROR,
            message="Could not connect to Flutterwave.",
            payload={"reason": "connection_error"},
        )
        raise

    except FlutterwaveAPIError as exc:
        PaymentEvent.objects.create(
            payment=payment,
            event_type=PaymentEvent.EventType.ERROR,
            message="Flutterwave rejected the initiation request.",
            payload={
                "http_status": exc.status_code,
                "message": str(exc),
            },
        )

        # A definite client-side rejection is marked FAILED.
        # A server error may be uncertain, so leave it PENDING.
        if exc.status_code is not None and 400 <= exc.status_code < 500:
            payment.status = Payment.Status.FAILED
            payment.gateway_status = "REJECTED"
            payment.save(
                update_fields=["status", "gateway_status", "updated_at"]
            )

        raise

    # Extract the authorization information from the response.
    authorization = (
        response.get("meta", {}).get("authorization", {})
    )

    redirect_url = authorization.get("redirect", "")
    authorization_mode = authorization.get("mode", "")

    gateway_status = response.get("status", "")

    # Record only selected response information.
    # Never store authorization headers or secret keys.
    PaymentEvent.objects.create(
        payment=payment,
        event_type=PaymentEvent.EventType.INITIATION_RESPONSE,
        message=response.get("message", "Flutterwave response received."),
        payload={
            "status": gateway_status,
            "message": response.get("message", ""),
            "authorization_mode": authorization_mode,
            "redirect_received": bool(redirect_url),
        },
    )

    if gateway_status == "success":
        with transaction.atomic():
            payment.status = Payment.Status.PROCESSING
            payment.gateway_status = gateway_status
            payment.authorization_url = redirect_url
            payment.save(
                update_fields=[
                    "status",
                    "gateway_status",
                    "authorization_url",
                    "updated_at",
                ]
            )

            PaymentEvent.objects.create(
                payment=payment,
                event_type=PaymentEvent.EventType.STATUS_CHANGE,
                message="Payment moved to PROCESSING.",
                payload={"new_status": Payment.Status.PROCESSING},
            )

    else:
        payment.status = Payment.Status.FAILED
        payment.gateway_status = gateway_status
        payment.save(
            update_fields=["status", "gateway_status", "updated_at"]
        )

    return response
