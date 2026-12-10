from django.http import HttpResponse


def home(request):
    return HttpResponse(
        "<h1>Welcome to ABIB Mobile Payments</h1>"
        "<p>Learn MTN and Airtel Money integration with Django.</p>"
    )