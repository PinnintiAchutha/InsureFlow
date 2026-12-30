# InsureFlow API Documentation

Interactive OpenAPI / Swagger UI is available locally at:
- `/api/v1/docs/`
- `/api/v1/schema/`

## Authentication
Obtain a JWT token pair via `POST /api/v1/auth/token/` with `username` and `password`, then pass `Authorization: Bearer <access_token>`.

## Primary Endpoints
- `/api/v1/auth/`
- `/api/v1/customers/`
- `/api/v1/agents/`
- `/api/v1/staff/`
- `/api/v1/products/`
- `/api/v1/policies/`
- `/api/v1/premiums/calculate/`
- `/api/v1/claims/`
- `/api/v1/underwriting/`
- `/api/v1/payments/records/`
- `/api/v1/renewals/`
- `/api/v1/documents/`
- `/api/v1/notifications/`
- `/api/v1/analytics/portfolio/`
- `/api/v1/reports/<report_type>/`
- `/api/v1/audit/logs/`
- `/api/v1/administration/stats/`
