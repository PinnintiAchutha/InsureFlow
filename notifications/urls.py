"""Web URLs for notifications."""
from django.http import HttpResponse
from django.urls import path

app_name = "notifications"
urlpatterns = [
    path("", lambda r: HttpResponse("notifications index"), name="list"),
]
