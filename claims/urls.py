"""Web URLs for claims."""
from django.urls import path
from claims import views

app_name = "claims"

urlpatterns = [
    path("", views.claim_list_view, name="list"),
    path("create/", views.claim_create_view, name="create"),
    path("<int:pk>/", views.claim_detail_view, name="detail"),
    path("<int:pk>/transition/", views.claim_transition_view, name="transition"),
]
