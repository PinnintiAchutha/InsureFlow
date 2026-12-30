"""Web URLs for claims."""
from django.http import HttpResponse
from django.urls import path

app_name = "claims"
urlpatterns = [
    path("", lambda r: HttpResponse("claims index"), name="list"),
]
