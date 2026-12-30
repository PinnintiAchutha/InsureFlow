"""Web and API views for Document Management."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import permissions, viewsets
from documents.forms import DocumentUploadForm
from documents.models import Document
from documents.serializers import DocumentSerializer
from documents.services import get_documents_for_user, upload_document


@login_required
def document_list_view(request):
    qs = get_documents_for_user(request.user)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "documents/list.html", {"page_obj": page_obj})


@login_required
def document_upload_view(request):
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            cd = form.cleaned_data
            upload_document(
                file_obj=cd["file"],
                title=cd["title"],
                category=cd["category"],
                uploaded_by=request.user,
                customer=cd.get("customer"),
                policy=cd.get("policy"),
                is_confidential=cd.get("is_confidential", False),
                notes=cd.get("notes", ""),
            )
            messages.success(request, "Document uploaded securely.")
            return redirect("documents:list")
    else:
        form = DocumentUploadForm()
    return render(request, "documents/form.html", {"form": form})


@login_required
def document_download_view(request, pk):
    doc = get_object_or_404(get_documents_for_user(request.user), pk=pk)
    if not doc.file:
        raise Http404("File not found.")
    return FileResponse(doc.file.open("rb"), as_attachment=True, filename=doc.file.name.split("/")[-1])


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["category", "is_confidential"]
    search_fields = ["title", "notes"]

    def get_queryset(self):
        return get_documents_for_user(self.request.user)
