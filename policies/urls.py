"""Web URLs for policies."""
from django.http import HttpResponse
from django.urls import path

app_name = "policies"
urlpatterns = [
    path("", lambda r: HttpResponse("policies index"), name="list"),
]
