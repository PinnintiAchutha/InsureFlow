"""Root URL configuration for InsureFlow."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("core.urls")),
    path("auth/", include("authentication.urls")),
    path("customers/", include("customers.urls")),
    path("agents/", include("agents.urls")),
    path("staff/", include("staff.urls")),
    path("products/", include("products.urls")),
    path("policies/", include("policies.urls")),
    path("premiums/", include("premiums.urls")),
    path("claims/", include("claims.urls")),
    path("underwriting/", include("underwriting.urls")),
    path("payments/", include("payments.urls")),
    path("renewals/", include("renewals.urls")),
    path("documents/", include("documents.urls")),
    path("notifications/", include("notifications.urls")),
    path("analytics/", include("analytics.urls")),
    path("reports/", include("reports.urls")),
    path("audit/", include("audit.urls")),
    path("administration/", include("administration.urls")),
    # REST API v1
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/auth/", include("authentication.api_urls")),
    path("api/v1/customers/", include("customers.api_urls")),
    path("api/v1/agents/", include("agents.api_urls")),
    path("api/v1/staff/", include("staff.api_urls")),
    path("api/v1/products/", include("products.api_urls")),
    path("api/v1/policies/", include("policies.api_urls")),
    path("api/v1/premiums/", include("premiums.api_urls")),
    path("api/v1/claims/", include("claims.api_urls")),
    path("api/v1/underwriting/", include("underwriting.api_urls")),
    path("api/v1/payments/", include("payments.api_urls")),
    path("api/v1/renewals/", include("renewals.api_urls")),
    path("api/v1/documents/", include("documents.api_urls")),
    path("api/v1/notifications/", include("notifications.api_urls")),
    path("api/v1/analytics/", include("analytics.api_urls")),
    path("api/v1/reports/", include("reports.api_urls")),
    path("api/v1/audit/", include("audit.api_urls")),
    path("api/v1/administration/", include("administration.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
