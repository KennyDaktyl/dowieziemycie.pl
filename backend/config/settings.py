"""
Django settings for the dowieziemycie.pl backend.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / ".env")


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    raw = os.environ.get(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "django-insecure-dev-key-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
# Daphne only ever binds to 127.0.0.1 (see the systemd unit) — always trust it
# regardless of what DJANGO_ALLOWED_HOSTS is set to, so the frontend's
# server-side fetches to http://127.0.0.1:<port> can never get DisallowedHost'd
# by an env value that forgot to list it explicitly.
ALLOWED_HOSTS = list({*env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1"), "127.0.0.1", "localhost"})

# Behind an nginx reverse proxy that terminates TLS — without this Django thinks
# every request is plain HTTP (nginx talks to it over http://127.0.0.1), which
# breaks CSRF's scheme check on POST requests (e.g. the admin login form).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    # Must come before django.contrib.staticfiles — Channels' documented
    # convention for making `manage.py runserver` itself ASGI/WebSocket-aware
    # in dev (otherwise it's plain WSGI and 404s on every ws:// route, even
    # though the exact same code works fine under daphne in production).
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third-party
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "channels",
    # local apps
    "apps.accounts",
    "apps.fleet",
    "apps.bookings",
    "apps.content",
    "apps.tracking",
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
    "config.middleware.SiteMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Database
# Defaults to sqlite for zero-setup local dev; docker-compose / production set
# DJANGO_DB_ENGINE=postgres via .env.
if os.environ.get("DJANGO_DB_ENGINE") == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "dowieziemycie"),
            "USER": os.environ.get("POSTGRES_USER", "dowieziemycie"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "dowieziemycie"),
            "HOST": os.environ.get("POSTGRES_HOST", "db"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# Channels — Redis-backed channel layer for the live-tracking WebSocket.
# Falls back to the in-memory layer (single-process only) when REDIS_URL is unset,
# so `manage.py runserver` works without Redis during early Phase 0/1 work.
REDIS_URL = os.environ.get("REDIS_URL")
if REDIS_URL:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {"hosts": [REDIS_URL]},
        }
    }
else:
    CHANNEL_LAYERS = {
        "default": {"BACKEND": "channels.layers.InMemoryChannelLayer"},
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pl"
TIME_ZONE = "Europe/Warsaw"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# DRF's ImageField builds absolute media URLs from the *current request's*
# Host header when MEDIA_URL is relative — harmless for browser-originated
# requests, but server-side fetches (Next.js SSR hitting the internal
# http://127.0.0.1:<port> address) would bake that unreachable internal URL
# straight into the HTML sent to the browser. Setting MEDIA_URL to an
# already-absolute public URL in production sidesteps that entirely.
MEDIA_URL = os.environ.get("MEDIA_URL", "media/")
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "apps.accounts.authentication.CustomerJWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "otp-request": "5/hour",
        "transport-inquiry": "5/hour",
    },
    # nginx (one proxy) appends the client IP to X-Forwarded-For; without
    # this DRF keys throttles on the whole header, which the client can
    # prefix with anything to dodge the limit.
    "NUM_PROXIES": int(os.environ.get("DRF_NUM_PROXIES", "1")),
}

from datetime import timedelta  # noqa: E402

# Customers log in with just phone+OTP (no password to re-enter), so we keep
# them signed in for a while. The frontend doesn't yet implement refresh-token
# rotation (planned follow-up), so the access token itself is long-lived for now;
# REFRESH_TOKEN_LIFETIME is the ceiling once that flow is wired up.
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=14),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "ROTATE_REFRESH_TOKENS": True,
}

# CORS — Next.js dev server + production frontend origin(s), across both
# dowieziemycie.pl and transfer247.pl.
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
)
CORS_ALLOW_CREDENTIALS = True
# django-cors-headers only allows a standard safe list of headers by default —
# X-Site (which frontend a request is for, see config.middleware) needs to be
# added explicitly or the browser's preflight rejects it.
from corsheaders.defaults import default_headers  # noqa: E402

CORS_ALLOW_HEADERS = (*default_headers, "x-site")

# Make sure app-level logger.info() calls (e.g. the console SMS backend
# printing OTP codes in dev) actually reach the runserver console — Django's
# own default logging config only wires up handlers for its own loggers.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "apps": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

# Real driving-distance lookups for pricing (apps/bookings/routing.py).
# Defaults to OSRM's public demo server — fine for low volume/dev. Point this
# at a self-hosted OSRM instance (docker-compose `osrm` service) for
# production traffic or once live-tracking ETA (Phase 4) needs it too.
OSRM_BASE_URL = os.environ.get("OSRM_BASE_URL", "https://router.project-osrm.org")

# SMS OTP gateway — see apps/accounts/sms.py. "console" (dev) logs the code;
# "smsapi" sends through the user's SMSAPI.pl account.
SMS_BACKEND = os.environ.get("SMS_BACKEND", "console")
SMSAPI_TOKEN = os.environ.get("SMSAPI_TOKEN", "")
# Each brand needs its own registered/verified alphanumeric sender ID with
# SMSAPI.pl — a customer texted about a dowieziemycie.pl booking should see
# "dowieziemycie" as the sender, not "transfer247". SMSAPI_SENDER_NAME is
# the fallback used when a site-specific one isn't configured (or hasn't
# been verified by SMSAPI yet).
SMSAPI_SENDER_NAME = os.environ.get("SMSAPI_SENDER_NAME", "")
SMSAPI_SENDER_NAMES = {
    "dowieziemycie": os.environ.get("SMSAPI_SENDER_NAME_DOWIEZIEMYCIE", "") or SMSAPI_SENDER_NAME,
    "transfer247": os.environ.get("SMSAPI_SENDER_NAME_TRANSFER247", "") or SMSAPI_SENDER_NAME,
}

# A booking scheduled at least this many hours out gets the advance/"reserved"
# tier price; anything sooner (or a booking for right now) gets the pricier
# on-demand rate. See apps/bookings/models.PricingTier.
ADVANCE_BOOKING_THRESHOLD_HOURS = int(os.environ.get("ADVANCE_BOOKING_THRESHOLD_HOURS", "2"))

# On-demand cache revalidation of the Next.js frontends (apps/content/
# revalidation.py): a content change in Admin POSTs the affected cache tags
# to each brand's /api/revalidate. Internal URLs (127.0.0.1:<port>) on the
# VPS; an empty URL or secret turns it off for that brand (dev, tests).
FRONTEND_REVALIDATE_URLS = {
    "dowieziemycie": os.environ.get("REVALIDATE_URL_DOWIEZIEMYCIE", ""),
    "transfer247": os.environ.get("REVALIDATE_URL_TRANSFER247", ""),
}
REVALIDATE_SECRET = os.environ.get("REVALIDATE_SECRET", "")

# IndexNow (apps/content/indexnow.py): an Admin change of a public page
# submits its URLs to Bing & co. The same key is served by both frontends
# as /<key>.txt; empty turns submitting off (dev, tests).
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "")

# Email notifications for the confirm-before-pay booking workflow (see
# apps/bookings/notifications.py). "console" (dev) prints the message instead
# of sending it; set EMAIL_BACKEND=smtp + the EMAIL_HOST_* vars in prod.
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if os.environ.get("EMAIL_BACKEND", "console") == "smtp"
    else "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "true") == "true"
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "no-reply@dowieziemycie.pl")


def _email_account(prefix: str, fallback_from: str) -> dict:
    """One mailbox per brand (kontakt@dowieziemycie.pl / kontakt@transfer247.pl)
    — a customer emailed about a transfer247.pl booking should see that
    inbox as the sender, not the sibling brand's. Every field falls back to
    the shared EMAIL_* settings above when a site-specific one isn't set, so
    this works unconfigured (both brands share one mailbox, or none at all
    while EMAIL_BACKEND=console) exactly like before this existed."""
    username = os.environ.get(f"EMAIL_HOST_USER_{prefix}", "") or EMAIL_HOST_USER
    use_tls_raw = os.environ.get(f"EMAIL_USE_TLS_{prefix}", "")
    return {
        "host": os.environ.get(f"EMAIL_HOST_{prefix}", "") or EMAIL_HOST,
        "port": int(os.environ.get(f"EMAIL_PORT_{prefix}", "") or EMAIL_PORT),
        "username": username,
        "password": os.environ.get(f"EMAIL_HOST_PASSWORD_{prefix}", "") or EMAIL_HOST_PASSWORD,
        "use_tls": (use_tls_raw == "true") if use_tls_raw else EMAIL_USE_TLS,
        # The "From" address should normally match the authenticated mailbox
        # (username) or a lot of SMTP providers reject/flag the message —
        # prefer that over a separately-typed DEFAULT_FROM_EMAIL_* value.
        "from_email": os.environ.get(f"DEFAULT_FROM_EMAIL_{prefix}", "") or username or fallback_from,
    }


EMAIL_ACCOUNTS = {
    "dowieziemycie": _email_account("DOWIEZIEMYCIE", DEFAULT_FROM_EMAIL),
    "transfer247": _email_account("TRANSFER247", DEFAULT_FROM_EMAIL),
}

# Stripe — one shared account for both brands (see apps/bookings/payments.py).
# Empty by default; create_payment_intent() raises a clear PaymentError instead
# of hitting the Stripe API when STRIPE_SECRET_KEY isn't set yet.
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
