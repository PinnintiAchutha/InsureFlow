"""Security, RBAC, and route availability matrix tests across all 19+ pages and APIs."""
import pytest
from authentication.models import User, UserRole


WEB_STAFF_ROUTES = [
    "/dashboard/",
    "/customers/",
    "/customers/create/",
    "/agents/",
    "/staff/",
    "/products/",
    "/products/create/",
    "/products/compare/",
    "/policies/",
    "/policies/create/",
    "/premiums/calculator/",
    "/claims/",
    "/claims/create/",
    "/underwriting/",
    "/payments/",
    "/payments/create/",
    "/renewals/",
    "/documents/",
    "/documents/upload/",
    "/notifications/",
    "/analytics/",
    "/reports/",
    "/audit/",
    "/administration/",
    "/auth/profile/",
]

ADMIN_ONLY_DENIED_FOR_CUSTOMER = [
    "/staff/",
    "/underwriting/",
    "/analytics/",
    "/reports/",
    "/audit/",
    "/administration/",
]

API_ENDPOINTS_STAFF = [
    "/api/v1/auth/users/",
    "/api/v1/customers/",
    "/api/v1/agents/",
    "/api/v1/staff/",
    "/api/v1/products/",
    "/api/v1/policies/",
    "/api/v1/premiums/history/",
    "/api/v1/claims/",
    "/api/v1/underwriting/",
    "/api/v1/payments/records/",
    "/api/v1/payments/refunds/",
    "/api/v1/payments/commissions/",
    "/api/v1/renewals/",
    "/api/v1/documents/",
    "/api/v1/notifications/",
    "/api/v1/analytics/portfolio/",
    "/api/v1/reports/policies/",
    "/api/v1/audit/logs/",
    "/api/v1/audit/activities/",
]


@pytest.mark.django_db
@pytest.mark.parametrize("url", WEB_STAFF_ROUTES)
def test_anonymous_user_redirected_to_login(client, url):
    resp = client.get(url)
    assert resp.status_code == 302
    assert "/auth/login/" in resp.url


@pytest.mark.django_db
@pytest.mark.parametrize("url", WEB_STAFF_ROUTES)
def test_admin_can_access_all_routes(client, url):
    admin = User.objects.create_user(
        username="rbac_admin",
        email="rbac_admin@ex.com",
        password="Password123!",
        role=UserRole.ADMIN,
    )
    client.force_login(admin)
    resp = client.get(url)
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("url", ADMIN_ONLY_DENIED_FOR_CUSTOMER)
def test_customer_denied_admin_routes(client, url):
    cust = User.objects.create_user(
        username="rbac_cust",
        email="rbac_cust@ex.com",
        password="Password123!",
        role=UserRole.CUSTOMER,
    )
    client.force_login(cust)
    resp = client.get(url)
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("endpoint", API_ENDPOINTS_STAFF)
def test_api_endpoints_require_auth_and_work_for_admin(endpoint):
    from rest_framework.test import APIClient

    api = APIClient()
    unauth = api.get(endpoint)
    assert unauth.status_code in (401, 403)

    admin = User.objects.create_user(
        username="api_adm",
        email="api_adm@ex.com",
        password="Password123!",
        role=UserRole.ADMIN,
    )
    api.force_authenticate(user=admin)
    auth_resp = api.get(endpoint)
    assert auth_resp.status_code == 200
