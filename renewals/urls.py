"""Web URLs for renewals."""
from django.http import HttpResponse
from django.urls import path

app_name = "renewals"
urlpatterns = [
    path("", lambda r: HttpResponse("renewals index"), name="list"),
]
