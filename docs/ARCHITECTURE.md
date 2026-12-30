# InsureFlow Architecture

InsureFlow follows a modular Django layered architecture:
- **Models Layer (`models.py`)**: Normalized relational models with indexes, constraints, and soft-delete support (`core.models.SoftDeleteModel`).
- **Service Layer (`services.py`)**: Transactional business logic (`@transaction.atomic`), audit logging, and domain rules decoupled from HTTP views.
- **Presentation Layer (`views.py`, `forms.py`, `templates/`)**: Bootstrap 5 + Chart.js server-rendered enterprise UI with dark/light theme support.
- **API Layer (`serializers.py`, `api_urls.py`)**: Django REST Framework ViewSets with SimpleJWT authentication and drf-spectacular OpenAPI schema at `/api/v1/docs/`.
