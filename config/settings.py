"""Django settings. Every machine-specific or secret value comes from the environment."""

import sys
from pathlib import Path

from dotenv import load_dotenv

from config.env import env_bool, env_list, env_str

BASE_DIR = Path(__file__).resolve().parent.parent

# On the PC the values live in .env; in CI and production they are real environment
# variables, which load_dotenv never overrides.
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = env_str("DJANGO_SECRET_KEY")
DEBUG = env_bool("DJANGO_DEBUG")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")


# django.contrib.admin is left out on purpose: it would let data be edited without the
# service rules (RF-45) and without the action log (RNF-07).
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Exclusion constraints on bookings (RF-07, RF-44).
    "django.contrib.postgres",
    "common",
    "accounts",
    "courts",
    "bookings",
    "notifications",
    "audit",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Replaces Django's LocaleMiddleware, which would follow the browser's language.
    "accounts.middleware.UserLanguageMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "accounts.middleware.PasswordChangeRequiredMiddleware",
]

ROOT_URLCONF = "config.urls"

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
                # Unread counter in the menu (RF-38).
                "notifications.context_processors.unread_notifications",
                # Bookings to close, always visible to the admin (Funzioni admin, punto 4).
                "bookings.context_processors.to_close",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database: PostgreSQL only, also for tests (exclusion constraints, RNF-04).
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env_str("POSTGRES_DB"),
        "USER": env_str("POSTGRES_USER"),
        "PASSWORD": env_str("POSTGRES_PASSWORD"),
        # 127.0.0.1, not localhost: on Windows localhost tries IPv6 first and can hang.
        "HOST": env_str("POSTGRES_HOST", "127.0.0.1"),
        "PORT": env_str("POSTGRES_PORT", "5432"),
        # Fail with a clear error instead of waiting forever for an unreachable server.
        "OPTIONS": {"connect_timeout": 10},
    }
}


# Users log in with their card code (RF-31).
AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "login"

# Sessions end after 30 minutes of inactivity: the admin uses a shared PC (RNF-05).
SESSION_COOKIE_AGE = 30 * 60
SESSION_SAVE_EVERY_REQUEST = True

# Only the length rule of RNF-05: other checks would add rules not in the requirements.
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
]

# "manage.py test" only: the tests create hundreds of users, and the default hash is slow on
# purpose. A fast hash there, as the Django testing docs suggest; the site keeps the default.
TESTING = sys.argv[1:2] == ["test"]
if TESTING:
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


# Internationalization (RNF-02, RNF-03, RNF-10).
# Source strings are Italian; locale/en holds the English translation.
LANGUAGE_CODE = "it"
LANGUAGES = [
    ("it", "Italiano"),
    ("en", "English"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
# Dates as dd/mm/yyyy and 24-hour times in both languages.
FORMAT_MODULE_PATH = ["config.formats"]
USE_I18N = True
# Instants are stored in UTC and shown in Italian time, daylight saving included.
TIME_ZONE = "Europe/Rome"
USE_TZ = True


# Static files. In production collectstatic copies them to STATIC_ROOT, served by Caddy.
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Production behind Caddy (RNF-05). Only set there: with it on, the pages of the tests would
# answer with a redirect to https, and the hashed static names would need collectstatic.
HTTPS = env_bool("DJANGO_HTTPS")
if HTTPS:
    SECURE_SSL_REDIRECT = True
    # Caddy talks plain HTTP to gunicorn and says in this header that the browser used HTTPS.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # One year; no subdomains and no preload list, so it is easy to undo.
    SECURE_HSTS_SECONDS = 365 * 24 * 60 * 60
    # File names carry a hash of their content: a new CSS gets a new name, never an old cached copy.
    STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
    }

# Data controller named in the privacy notice (RNF-06): required in production, optional on the PC.
PRIVACY_OWNER = env_str("PRIVACY_OWNER") if HTTPS else env_str("PRIVACY_OWNER", "")
PRIVACY_CONTACT = env_str("PRIVACY_CONTACT") if HTTPS else env_str("PRIVACY_CONTACT", "")


# Unexpected errors go to the container output (docker compose logs web), not by email:
# the project sends no email. 403 and 404 are expected answers and are not logged.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {"format": "{asctime} {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain"},
    },
    "loggers": {
        "django": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}
