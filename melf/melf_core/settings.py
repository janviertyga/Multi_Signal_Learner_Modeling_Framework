"""
Django settings for the Multi-Signal Learner Modeling Framework (MELF) prototype.

This project implements the prototype architecture specified in Section 3.5
("System Design and Architecture") and Section 3.6 ("Implementation
Technologies") of the research proposal:

    Design and Evaluation of a Multi-Signal Learner Modeling Framework for
    Adaptive, Interpretable E-Learning Recommendations in Rwanda

Layer 2 (API gateway / application layer) is implemented here with Django +
Django REST Framework. See README.md for the full layer-by-layer mapping.
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-insecure-secret-key-change-in-production")
DEBUG = os.getenv("DJANGO_DEBUG", "True") == "True"
ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "*").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third-party
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "django_celery_results",
    # MELF apps (mapped to Section 3.5.1 layers — see README.md)
    "accounts",
    "content",
    "interaction",
    "learning",
    "recommendations",
    "sync_api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "melf_core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "melf_core.wsgi.application"
ASGI_APPLICATION = "melf_core.asgi.application"

# --------------------------------------------------------------------------
# Database (Section 3.6.2): PostgreSQL in production/pilot deployment.
# Falls back to SQLite automatically when POSTGRES_HOST is not set, so the
# prototype can be evaluated locally with zero external services.
# --------------------------------------------------------------------------
if os.getenv("POSTGRES_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("POSTGRES_DB", "melf"),
            "USER": os.getenv("POSTGRES_USER", "melf"),
            "PASSWORD": os.getenv("POSTGRES_PASSWORD", "melf"),
            "HOST": os.getenv("POSTGRES_HOST", "localhost"),
            "PORT": os.getenv("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Kigali"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --------------------------------------------------------------------------
# CORS (Section 3.5.1, Layer 2): allow the React client (melf-frontend/,
# Section 3.6.3) — served from Vite's dev server or any static host — to
# call this API directly during local development and the pilot.
# --------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = os.getenv(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")
CORS_ALLOW_CREDENTIALS = True

# --------------------------------------------------------------------------
# Django REST Framework — API gateway / application layer (Section 3.5.1, Layer 2)
# --------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=8),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=14),
}

# --------------------------------------------------------------------------
# Redis / Celery (Section 3.6.2, 3.6.3): async learner-model updates,
# at-risk alert pushes, and delta-sync reconciliation.
# CELERY_TASK_ALWAYS_EAGER defaults to True so the prototype runs
# synchronously without a Redis broker for local evaluation; set to False
# (and provide REDIS_URL) for the deployed pilot topology (Section 3.5.7).
# --------------------------------------------------------------------------
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = "django-db"
CELERY_TASK_ALWAYS_EAGER = os.getenv("CELERY_TASK_ALWAYS_EAGER", "True") == "True"
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"

# --------------------------------------------------------------------------
# Learner modeling engine defaults (Section 3.5.6 / 3.6.1) — BKT priors.
# These are transparent, inspectable parameters (per Objective 2's
# interpretability requirement) rather than an opaque model.
# --------------------------------------------------------------------------
BKT_DEFAULT_PARAMS = {
    "p_init": 0.30,   # prior probability learner already knows the skill
    "p_transit": 0.20,  # probability of learning the skill on a given opportunity
    "p_slip": 0.10,   # probability of an incorrect response despite mastery
    "p_guess": 0.20,  # probability of a correct response despite non-mastery
}
MASTERY_THRESHOLD = float(os.getenv("MASTERY_THRESHOLD", "0.80"))
AT_RISK_THRESHOLD = float(os.getenv("AT_RISK_THRESHOLD", "0.35"))

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
