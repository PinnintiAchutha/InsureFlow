"""Document storage usage and category breakdown metrics."""
from django.db.models import Count, Sum
from documents.models import Document


def get_document_storage_metrics() -> dict:
    """Return total stored bytes and document counts grouped by category."""
    total_bytes = Document.objects.aggregate(total=Sum("file_size_bytes"))["total"] or 0
    by_cat = list(Document.objects.values("category").annotate(count=Count("id")))
    return {"total_bytes": total_bytes, "by_category": by_cat}
