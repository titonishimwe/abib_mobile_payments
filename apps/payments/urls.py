from django.urls import path

from . import views


app_name = "payments"

urlpatterns = [
    path(
        "",
        views.payment_form,
        name="payment_form",
    ),

    path(
        "<str:reference>/status/",
        views.payment_status,
        name="payment_status",
    ),
]