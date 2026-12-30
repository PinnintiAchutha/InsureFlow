"""Web URLs for payments."""
from django.http import HttpResponse
from django.urls import path

app_name = "payments"
urlpatterns = [
    path("", lambda r: HttpResponse("payments index"), name="list"),
]
