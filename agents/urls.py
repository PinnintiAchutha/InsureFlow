"""Web URLs for agents."""
from django.http import HttpResponse
from django.urls import path

app_name = "agents"
urlpatterns = [
    path("", lambda r: HttpResponse("agents index"), name="list"),
]
