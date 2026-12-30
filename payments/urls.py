"""Web URLs for payments."""
from django.urls import path
from payments import views

app_name = "payments"

urlpatterns = [
    path("", views.payment_list_view, name="list"),
    path("create/", views.payment_create_view, name="create"),
    path("<int:pk>/reconcile/", views.payment_reconcile_view, name="reconcile"),
]
