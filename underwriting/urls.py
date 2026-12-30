from django.http import HttpResponse
from django.urls import path
app_name = "underwriting"
urlpatterns = [path("", lambda r: HttpResponse("underwriting"), name="dashboard")]
