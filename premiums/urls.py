from django.http import HttpResponse
from django.urls import path
app_name = "premiums"
urlpatterns = [path("calculator/", lambda r: HttpResponse("calculator"), name="calculator")]
