"""Web URLs for agents."""
from django.urls import path
from agents import views

app_name = "agents"

urlpatterns = [
    path("", views.agent_list_view, name="list"),
    path("<int:pk>/", views.agent_detail_view, name="detail"),
    path("<int:pk>/edit/", views.agent_edit_view, name="edit"),
]
