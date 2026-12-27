from pathlib import Path
import json
import os
import shutil
import tempfile
from urllib.parse import parse_qs, unquote, urlparse

from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR / ".env.local", override=True)

IS_VERCEL = os.getenv("VERCEL") == "1"

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or os.getenv("SECRET_KEY")
if IS_VERCEL and not SECRET_KEY:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be configured in the Vercel environment.")
if not SECRET_KEY:
    SECRET_KEY = "local-development-only-change-before-deploying"
DEBUG = os.getenv("DEBUG", "False" if IS_VERCEL else "True").lower() == "true"
if IS_VERCEL and DEBUG:
    raise ImproperlyConfigured("DEBUG must be disabled in the Vercel environment.")

configured_hosts = os.getenv("ALLOWED_HOSTS", "").strip()
if configured_hosts:
    ALLOWED_HOSTS = [host.strip() for host in configured_hosts.split(",") if host.strip()]
else:
    ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
    if IS_VERCEL:
        allowed_origins = [os.getenv("PUBLIC_SITE_URL", "https://campus-pulse-lac.vercel.app")]
        vercel_url = os.getenv("VERCEL_URL", "").strip()
        if vercel_url:
            allowed_origins.append(f"https://{vercel_url}")
        for allowed_origin in allowed_origins:
            allowed_host = urlparse(allowed_origin if "://" in allowed_origin else f"https://{allowed_origin}").hostname
            if allowed_host and allowed_host not in ALLOWED_HOSTS:
                ALLOWED_HOSTS.append(allowed_host)
if IS_VERCEL and (not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS):
    raise ImproperlyConfigured("Configure explicit ALLOWED_HOSTS for the Vercel deployment.")

configured_csrf_origins = os.getenv("CSRF_TRUSTED_ORIGINS", "").strip()
if configured_csrf_origins:
    CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in configured_csrf_origins.split(",") if origin.strip()]
else:
    CSRF_TRUSTED_ORIGINS = [f"https://{host}" for host in ALLOWED_HOSTS if IS_VERCEL and host not in {"127.0.0.1", "localhost"}]
if IS_VERCEL and any("*" in origin for origin in CSRF_TRUSTED_ORIGINS):
    raise ImproperlyConfigured("Configure exact CSRF_TRUSTED_ORIGINS for the Vercel deployment.")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "core",
    "events",
    "ministries",
    "members",
    "devotions",
    "prayers",
    "testimonies",
    "gallery",
    "leadership",
    "alumni",
    "communications",
    "treasury",
    "secretary",
    "pulse_live",
    "dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_identity",
                "pulse_live.context_processors.pulse_live_status",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


def database_config_from_url(database_url):
    """Parse hosted Postgres/MySQL DATABASE_URL values from Vercel providers."""
    parsed = urlparse(database_url)
    engine_map = {
        "postgres": "django.db.backends.postgresql",
        "postgresql": "django.db.backends.postgresql",
        "mysql": "django.db.backends.mysql",
    }
    engine = engine_map.get(parsed.scheme)
    if not engine:
        raise ValueError(f"Unsupported DATABASE_URL scheme: {parsed.scheme}")

    config = {
        "ENGINE": engine,
        "NAME": unquote(parsed.path.lstrip("/")),
        "USER": unquote(parsed.username or ""),
        "PASSWORD": unquote(parsed.password or ""),
        "HOST": parsed.hostname or "",
        "PORT": str(parsed.port or ("5432" if "postgresql" in engine else "3306")),
        "CONN_MAX_AGE": 600,
    }

    query = parse_qs(parsed.query)
    sslmode = query.get("sslmode", ["require" if "postgresql" in engine else ""])[0]
    if sslmode:
        config["OPTIONS"] = {"sslmode": sslmode}

    return config


# Production should use a hosted database. Prefer DATABASE_URL/POSTGRES_URL
# from Vercel Marketplace providers, then fall back to the original MySQL vars.
DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
USE_SQLITE_FALLBACK = (
    os.getenv("DB_ENGINE", "").lower() == "sqlite"
    or (IS_VERCEL and not DATABASE_URL and not os.getenv("DB_HOST"))
)

if DATABASE_URL:
    DATABASES = {
        "default": database_config_from_url(DATABASE_URL)
    }
elif USE_SQLITE_FALLBACK:
    sqlite_name = BASE_DIR / "db.sqlite3"
    if IS_VERCEL:
        sqlite_name = Path(os.getenv("SQLITE_NAME", Path(tempfile.gettempdir()) / "campus_pulse.sqlite3"))
        bundled_demo_db = BASE_DIR / "db.sqlite3"
        if bundled_demo_db.exists() and not sqlite_name.exists():
            sqlite_name.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bundled_demo_db, sqlite_name)

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": sqlite_name,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("DB_NAME", "campus_pulse_db"),
            "USER": os.getenv("DB_USER", "root"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "3306"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }

# Neon/Vercel's pooled Postgres connections use transaction pooling. Django's
# server-side cursors can outlive the transaction on that pool and fail with
# "portal does not exist" while rendering lazy querysets. Keep PostgreSQL
# querysets on client-side cursors so they work across pooled connections.
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = os.getenv("STATIC_URL", "/static/")
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = os.getenv("MEDIA_URL", "/media/")
MEDIA_ROOT = BASE_DIR / "media"
DASHBOARD_FILE_UPLOADS_ENABLED = os.getenv("DASHBOARD_FILE_UPLOADS_ENABLED", "False").lower() == "true"
MEDIA_UPLOAD_SIGNING_KEY = os.getenv("MEDIA_UPLOAD_SIGNING_KEY", "")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:overview"
LOGOUT_REDIRECT_URL = "core:home"

# Email delivery for dashboard approval confirmations.
#
# On Vercel, set these as environment variables:
# EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD,
# DEFAULT_FROM_EMAIL, and optionally EMAIL_USE_TLS / EMAIL_USE_SSL.
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False").lower() == "true"
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER or "Campus Pulse <no-reply@campuspulse.org>")
SERVER_EMAIL = os.getenv("SERVER_EMAIL", DEFAULT_FROM_EMAIL)

FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "").strip()
FIREBASE_SERVICE_ACCOUNT_JSON = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
FCM_VAPID_KEY = os.getenv("FCM_VAPID_KEY", "").strip()
PUBLIC_SITE_URL = os.getenv("PUBLIC_SITE_URL", "https://campus-pulse-lac.vercel.app").strip().rstrip("/")
try:
    FIREBASE_WEB_CONFIG = json.loads(os.getenv("FIREBASE_WEB_CONFIG", "{}"))
except json.JSONDecodeError:
    FIREBASE_WEB_CONFIG = {}
if not isinstance(FIREBASE_WEB_CONFIG, dict):
    FIREBASE_WEB_CONFIG = {}
CRON_SECRET = os.getenv("CRON_SECRET", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6.3-astra").strip()

# WhatsApp Business Cloud API. Add these in Vercel to send reviewed dashboard
# messages from the official Campus Pulse WhatsApp Business number.
WHATSAPP_API_VERSION = os.getenv("WHATSAPP_API_VERSION", "v20.0")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")

# Pulse Live media provider settings. Django manages the app workflow; the
# configured provider handles WebRTC audio/video/screen-share transport.
LIVE_PROVIDER = os.getenv("LIVE_PROVIDER", "")
LIVE_API_KEY = os.getenv("LIVE_API_KEY", "")
LIVE_API_SECRET = os.getenv("LIVE_API_SECRET", "")
LIVE_SERVER_URL = os.getenv("LIVE_SERVER_URL", "")
DAILY_API_KEY = os.getenv("DAILY_API_KEY", "")
DAILY_DOMAIN = os.getenv("DAILY_DOMAIN", "")
TURN_SERVER = os.getenv("TURN_SERVER", "")
TURN_USERNAME = os.getenv("TURN_USERNAME", "")
TURN_PASSWORD = os.getenv("TURN_PASSWORD", "")

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True" if IS_VERCEL else "False").lower() == "true"
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000" if IS_VERCEL else "0"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = os.getenv("SECURE_HSTS_INCLUDE_SUBDOMAINS", "True").lower() == "true"
    SECURE_HSTS_PRELOAD = os.getenv("SECURE_HSTS_PRELOAD", "False").lower() == "true"
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
    SESSION_COOKIE_AGE = 60 * 60 * 12
    SESSION_COOKIE_SAMESITE = "Lax"
    CSRF_COOKIE_SAMESITE = "Lax"
