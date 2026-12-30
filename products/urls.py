"""Web URLs for products."""
from django.http import HttpResponse
from django.urls import path

app_name = "products"
urlpatterns = [
    path("", lambda r: HttpResponse("products index"), name="list"),
]
