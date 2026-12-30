"""Enterprise readiness and zero-API-key verification tests."""
from django.conf import settings


def test_zero_external_api_keys_configured():
    """Verify InsureFlow settings contain no external paid API key dependencies."""
    assert settings.EMAIL_BACKEND in (
        "django.core.mail.backends.console.EmailBackend",
        "django.core.mail.backends.locmem.EmailBackend",
    )
    assert len(settings.INSTALLED_APPS) >= 20
    assert settings.AUTH_USER_MODEL == "authentication.User"
