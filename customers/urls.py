"""Web URLs for customers."""
from django.http import HttpResponse
from django.urls import path

app_name = "customers"
urlpatterns = [
    path("", lambda r: HttpResponse("customers index"), name="list"),
]
