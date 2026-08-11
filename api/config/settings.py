import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-insecure-key-change-in-production")

DEBUG = os.environ.get("DJANGO_DEBUG", "false").lower() == "true"

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "rest_framework",
    "drf_spectacular",
    "common",
    "ibkr",
    "portfolio",
]

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # No app-level user accounts exist — all auth is delegated to the IBKR gateway.
    # Left unset, DRF's request.user resolution falls back to django.contrib.auth's
    # AnonymousUser, which requires django.contrib.auth/contenttypes in INSTALLED_APPS
    # (neither of which this project has, by design). Setting both explicitly avoids
    # ever touching that import chain.
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "IMT API",
    "DESCRIPTION": (
        "IBKR Management Tool API\n\n"
        "**Not authenticated with IBKR?** [Log in to the IBKR gateway](http://localhost:5000) "
        "first — endpoints will fail until the gateway session is authenticated."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"

# No app previously rendered HTML (every view returns JSON directly), so no TEMPLATES
# setting existed. drf-spectacular's Swagger UI view needs Django's template engine to
# render its bundled swagger_ui.html — APP_DIRS finds it inside the drf_spectacular package.
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [],
        },
    },
]

DATABASES = {
    "default": dj_database_url.parse(
        os.environ["DATABASE_URL"],
        conn_max_age=600,
        conn_health_checks=True,
    )
}

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}

IBKR_GATEWAY_URL = os.environ.get("IBKR_GATEWAY_URL", "http://ibkr-gateway:5000")
TICKLE_INTERVAL_SECONDS = int(os.environ.get("TICKLE_INTERVAL_SECONDS", "55"))
