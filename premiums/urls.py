"""Web URLs for premiums."""
from django.urls import path
from premiums import views

app_name = "premiums"

urlpatterns = [
    path("calculator/", views.calculator_view, name="calculator"),
]
