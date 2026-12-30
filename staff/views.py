"""Web and API views for staff management."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import viewsets
from core.permissions import IsAdminOrStaff, role_required
from staff.forms import StaffForm
from staff.models import Staff
from staff.serializers import StaffSerializer


@role_required("ADMIN", "STAFF")
def staff_list_view(request):
    qs = Staff.objects.select_related("user", "supervisor").all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(employee_id__icontains=q) | qs.filter(user__username__icontains=q)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "staff/list.html", {"page_obj": page_obj, "q": q})


@role_required("ADMIN")
def staff_edit_view(request, pk):
    staff_obj = get_object_or_404(Staff, pk=pk)
    if request.method == "POST":
        form = StaffForm(request.POST, instance=staff_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Staff record updated.")
            return redirect("staff:list")
    else:
        form = StaffForm(instance=staff_obj)
    return render(request, "staff/form.html", {"form": form, "staff_obj": staff_obj})


class StaffViewSet(viewsets.ModelViewSet):
    queryset = Staff.objects.select_related("user", "supervisor").all()
    serializer_class = StaffSerializer
    permission_classes = [IsAdminOrStaff]
    filterset_fields = ["department", "is_active_staff"]
    search_fields = ["employee_id", "user__username", "designation"]
