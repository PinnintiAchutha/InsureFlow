"""Web URLs for staff."""
from django.urls import path
from staff import views

app_name = "staff"

urlpatterns = [
    path("", views.staff_list_view, name="list"),
    path("<int:pk>/edit/", views.staff_edit_view, name="edit"),
]
