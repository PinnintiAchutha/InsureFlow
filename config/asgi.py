"""ASGI config for InsureFlow project."""
import os
from django.core.asgi import get_asgi_application

env = os.environ.get("DJANGO_ENV", "production")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{env}")

application = get_asgi_application()
