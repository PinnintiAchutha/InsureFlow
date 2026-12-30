"""Document checksum integrity verification and duplicate detection."""
from documents.models import Document
from documents.services import compute_file_sha256


def verify_document_integrity(doc: Document) -> bool:
    """Recompute SHA-256 of stored file and compare against stored checksum."""
    if not doc.file or not doc.checksum_sha256:
        return False
    with doc.file.open("rb") as fh:
        actual = compute_file_sha256(fh)
    return actual == doc.checksum_sha256


def find_duplicate_documents(checksum_sha256: str):
    """Return existing documents matching a given SHA-256 checksum."""
    return Document.objects.filter(checksum_sha256=checksum_sha256)
