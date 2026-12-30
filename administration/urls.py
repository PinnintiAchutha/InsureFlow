from django.http import HttpResponse
from django.urls import path
app_name = "administration"
urlpatterns = [path("", lambda r: HttpResponse("administration"), name="dashboard")]
