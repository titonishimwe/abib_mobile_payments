from django.contrib import admin

from .models import Payment, PaymentEvent


class PaymentEventInline(admin.TabularInline):
    model = PaymentEvent

    extra = 0
    can_delete = False

    fields = (
        "event_type",
        "message",
        "payload",
        "created_at",
    )

    readonly_fields = (
        "event_type",
        "message",
        "payload",
        "created_at",
    )

    ordering = ("created_at",)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "reference",
        "customer_name",
        "phone_number",
        "provider",
        "amount",
        "currency",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "provider",
        "currency",
        "created_at",
    )

    search_fields = (
        "reference",
        "customer_name",
        "customer_email",
        "phone_number",
        "order_id",
        "transaction_id",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "reference",
        "order_id",
        "amount",
        "currency",
        "provider",
        "phone_number",
        "status",
        "gateway_status",
        "transaction_id",
        "authorization_url",
        "created_at",
        "updated_at",
        "completed_at",
    )

    fieldsets = (
        (
            "Payment Identification",
            {
                "fields": (
                    "reference",
                    "order_id",
                    "status",
                )
            },
        ),
        (
            "Customer Information",
            {
                "fields": (
                    "customer_name",
                    "customer_email",
                    "phone_number",
                )
            },
        ),
        (
            "Payment Information",
            {
                "fields": (
                    "provider",
                    "amount",
                    "currency",
                )
            },
        ),
        (
            "Flutterwave Information",
            {
                "fields": (
                    "gateway_status",
                    "transaction_id",
                    "authorization_url",
                )
            },
        ),
        (
            "Dates",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                    "completed_at",
                )
            },
        ),
    )

    inlines = [PaymentEventInline]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        return queryset.select_related()