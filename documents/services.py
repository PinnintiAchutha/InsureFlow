"""Service layer for Document Management."""
import hashlib
from audit.models import AuditAction
from audit.services import log_audit_event
from documents.models import Document


def compute_file_sha256(file_obj) -> str:
    """Compute SHA-256 checksum for an uploaded file."""
    hasher = hashlib.sha256()
    for chunk in file_obj.chunks():
        hasher.update(chunk)
    file_obj.seek(0)
    return hasher.hexdigest()


def upload_document(*, file_obj, title: str, category: str, uploaded_by=None, customer=None, policy=None, claim=None, is_confidential: bool = False, notes: str = "") -> Document:
    """Persist a validated document with SHA-256 checksum and audit log."""
    checksum = compute_file_sha256(file_obj)
    doc = Document.objects.create(
        title=title,
        category=category,
        file=file_obj,
        uploaded_by=uploaded_by,
        customer=customer,
        policy=policy,
        claim=claim,
        file_size_bytes=file_obj.size,
        checksum_sha256=checksum,
        is_confidential=is_confidential,
        notes=notes,
    )
    log_audit_event(
        actor=uploaded_by,
        action=AuditAction.CREATE,
        model_name="Document",
        object_id=doc.pk,
        object_repr=doc.title,
        notes=f"Uploaded {category} document ({file_obj.size} bytes)",
    )
    return doc


def get_documents_for_user(user):
    qs = Document.objects.select_related("customer", "policy", "uploaded_by").all()
    if user.is_superuser or user.role in ("ADMIN", "STAFF"):
        return qs
    if user.role == "AGENT":
        return qs.filter(is_confidential=False)
    return qs.filter(customer__user=user, is_confidential=False)
