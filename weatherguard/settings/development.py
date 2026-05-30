"""
Development settings for WeatherGuard.

Inherits everything from base.py and applies development-specific overrides.
Set DJANGO_SETTINGS_MODULE=weatherguard.settings.development when running
locally.
"""

from .base import *  # noqa: F401, F403

# ---------------------------------------------------------------------------
# Core overrides
# ---------------------------------------------------------------------------

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# ---------------------------------------------------------------------------
# Database — default to SQLite for zero-config local development.
# Override DATABASE_URL in .env to point at a local Postgres instance.
# ---------------------------------------------------------------------------

from pathlib import Path  # noqa: E402 (already imported in base, but explicit here)
from decouple import config  # noqa: E402
import dj_database_url  # noqa: E402

_default_db = f'sqlite:///{BASE_DIR / "db.sqlite3"}'  # noqa: F405 (BASE_DIR from base)

DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL', default=_default_db),
        conn_max_age=0,  # no persistent connections in dev
    )
}

# ---------------------------------------------------------------------------
# Email — print to console in development
# ---------------------------------------------------------------------------

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# ---------------------------------------------------------------------------
# CORS — allow the local dev server
# ---------------------------------------------------------------------------

CORS_ALLOWED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]

# ---------------------------------------------------------------------------
# Django Debug Toolbar (optional — only activated if installed)
# ---------------------------------------------------------------------------

try:
    import debug_toolbar  # noqa: F401

    INSTALLED_APPS += ['debug_toolbar']  # noqa: F405
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')  # noqa: F405
    INTERNAL_IPS = ['127.0.0.1']
except ImportError:
    pass
