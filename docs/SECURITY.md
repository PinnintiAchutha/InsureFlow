# InsureFlow Security Documentation

- **Authentication & Hashing**: Django PBKDF2 password hashing and `AUTH_PASSWORD_VALIDATORS`.
- **CSRF & Clickjacking**: `CsrfViewMiddleware` and `XFrameOptionsMiddleware` (`DENY`).
- **RBAC**: `@role_required` decorators and DRF `IsAdminUserRole`, `IsAdminOrStaff`, `IsAgentOrAbove`, `IsOwnerOrStaff`.
- **File Upload Security**: Extension whitelist and 10 MB size limit enforced in `core.utils` plus SHA-256 checksums in `documents.services`.
- **Audit Trail**: Immutable `AuditLog` and `UserActivity` records with client IP capture.
- **Zero External API Keys**: No third-party credentials or external network dependencies.
