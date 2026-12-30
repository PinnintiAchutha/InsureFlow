"""Web URLs for policies."""
from django.urls import path
from policies import views

app_name = "policies"

urlpatterns = [
    path("", views.policy_list_view, name="list"),
    path("create/", views.policy_create_view, name="create"),
    path("<int:pk>/", views.policy_detail_view, name="detail"),
    path("<int:pk>/activate/", views.policy_activate_view, name="activate"),
    path("<int:pk>/cancel/", views.policy_cancel_view, name="cancel"),
]
