"""Web and API views for Local Notification Center."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from notifications.models import Notification
from notifications.serializers import NotificationSerializer
from notifications.services import mark_all_read, mark_notification_read


@login_required
def notification_list_view(request):
    items = Notification.objects.filter(recipient=request.user)
    return render(request, "notifications/list.html", {"notifications": items[:50]})


@login_required
def notification_mark_read_view(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    mark_notification_read(notif)
    return redirect("notifications:list")


@login_required
def notification_mark_all_read_view(request):
    if request.method == "POST":
        count = mark_all_read(request.user)
        messages.info(request, f"Marked {count} notification(s) as read.")
    return redirect("notifications:list")


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["category", "is_read"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        mark_notification_read(notif)
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        count = mark_all_read(request.user)
        return Response({"marked_read": count})
