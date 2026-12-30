"""Web URLs for documents."""
from django.http import HttpResponse
from django.urls import path

app_name = "documents"
urlpatterns = [
    path("", lambda r: HttpResponse("documents index"), name="list"),
]
