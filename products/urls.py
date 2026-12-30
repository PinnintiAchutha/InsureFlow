"""Web URLs for products."""
from django.urls import path
from products import views

app_name = "products"

urlpatterns = [
    path("", views.product_list_view, name="list"),
    path("create/", views.product_create_view, name="create"),
    path("compare/", views.product_compare_view, name="compare"),
    path("<int:pk>/", views.product_detail_view, name="detail"),
]
