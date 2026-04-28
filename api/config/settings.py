import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-insecure-key-change-in-production")

DEBUG = os.environ.get("DJANGO_DEBUG", "false").lower() == "true"

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "ibkr",
    "portfolio",
]

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"

IBKR_GATEWAY_URL = os.environ.get("IBKR_GATEWAY_URL", "http://ibkr-gateway:5000")
TICKLE_INTERVAL_SECONDS = int(os.environ.get("TICKLE_INTERVAL_SECONDS", "55"))
