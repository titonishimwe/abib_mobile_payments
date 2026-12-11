from decimal import Decimal

from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator

from .utils import generate_order_id, generate_payment_reference


class Payment(models.Model):

    class Provider(models.TextChoices):
        MTN = "MTN", "MTN Mobile Money"
        AIRTEL = "AIRTEL", "Airtel Money"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PROCESSING = "PROCESSING", "Processing"
        SUCCESSFUL = "SUCCESSFUL", "Successful"
        FAILED = "FAILED", "Failed"
        CANCELLED = "CANCELLED", "Cancelled"
        REVIEW = "REVIEW", "Under Review"

    # Unique payment identification
    reference = models.CharField(
        max_length=25,
        unique=True,
        default=generate_payment_reference,
        editable=False,
    )

    order_id = models.CharField(
        max_length=50,
        unique=True,
        default=generate_order_id,
        editable=False,
    )

    authorization_url = models.URLField(
    blank=True,
    default=""
    )

    # Customer information
    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    phone_number = models.CharField(max_length=20)

    # Payment information
    provider = models.CharField(
        max_length=10,
        choices=Provider.choices,
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1.00"))],
    )

    currency = models.CharField(
        max_length=3,
        default="RWF",
    )

    # Internal payment status
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )

    # Status reported by Flutterwave
    gateway_status = models.CharField(
        max_length=50,
        blank=True,
        default="",
    )

    # Flutterwave transaction identification
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["status", "created_at"],
                name="payment_status_date_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name="payment_amount_positive",
            ),
        ]

    def __str__(self):
        return f"{self.reference} - {self.status}"







class PaymentEvent(models.Model):

    class EventType(models.TextChoices):
        PAYMENT_CREATED = "PAYMENT_CREATED", "Payment Created"
        INITIATION_REQUEST = "INITIATION_REQUEST", "Initiation Request"
        INITIATION_RESPONSE = "INITIATION_RESPONSE", "Initiation Response"
        WEBHOOK_RECEIVED = "WEBHOOK_RECEIVED", "Webhook Received"
        VERIFICATION = "VERIFICATION", "Verification"
        STATUS_CHANGE = "STATUS_CHANGE", "Status Change"
        ERROR = "ERROR", "Error"

    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="events",
    )

    event_type = models.CharField(
        max_length=30,
        choices=EventType.choices,
    )

    message = models.TextField(blank=True)

    payload = models.JSONField(
        default=dict,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.payment.reference} - {self.event_type}"




    