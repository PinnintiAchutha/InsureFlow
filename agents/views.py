"""Web and API views for Agent management."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from agents.forms import AgentForm
from agents.models import Agent
from agents.serializers import AgentSerializer
from agents.services import get_agent_performance_summary
from core.permissions import IsAdminOrStaff, IsAgentOrAbove, role_required


@role_required("ADMIN", "STAFF", "AGENT")
def agent_list_view(request):
    qs = Agent.objects.select_related("user").all()
    q = request.GET.get("q", "").strip()
    territory = request.GET.get("territory", "").strip()
    if q:
        qs = qs.filter(agent_code__icontains=q) | qs.filter(user__username__icontains=q) | qs.filter(agency_name__icontains=q)
    if territory:
        qs = qs.filter(territory__icontains=territory)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "agents/list.html", {"page_obj": page_obj, "q": q, "territory": territory})


@role_required("ADMIN", "STAFF", "AGENT")
def agent_detail_view(request, pk):
    agent = get_object_or_404(Agent.objects.select_related("user"), pk=pk)
    perf = get_agent_performance_summary(agent)
    return render(request, "agents/detail.html", {"agent": agent, "perf": perf})


@role_required("ADMIN", "STAFF")
def agent_edit_view(request, pk):
    agent = get_object_or_404(Agent, pk=pk)
    if request.method == "POST":
        form = AgentForm(request.POST, instance=agent)
        if form.is_valid():
            form.save()
            messages.success(request, "Agent profile updated.")
            return redirect("agents:detail", pk=agent.pk)
    else:
        form = AgentForm(instance=agent)
    return render(request, "agents/form.html", {"form": form, "agent": agent})


class AgentViewSet(viewsets.ModelViewSet):
    queryset = Agent.objects.select_related("user").all()
    serializer_class = AgentSerializer
    permission_classes = [IsAgentOrAbove]
    filterset_fields = ["territory", "is_active_agent"]
    search_fields = ["agent_code", "license_number", "agency_name", "user__username"]

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsAdminOrStaff()]
        return super().get_permissions()

    @action(detail=True, methods=["get"])
    def performance(self, request, pk=None):
        agent = self.get_object()
        return Response(get_agent_performance_summary(agent))
