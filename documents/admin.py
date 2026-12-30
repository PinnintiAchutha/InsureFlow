"""Django Admin for documents."""
from django.contrib import admin
from documents.models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "file_size_bytes", "is_confidential", "uploaded_by", "created_at")
    list_filter = ("category", "is_confidential")
