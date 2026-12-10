from django.http import HttpResponse


def payment_home(request):
    return HttpResponse(
        "<h1>ABIB Mobile Payments</h1>"
        "<p>Payments application is ready.</p>"
    )