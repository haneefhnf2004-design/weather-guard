"""
Production settings for WeatherGuard.

Inherits everything from base.py and applies production-specific hardening.
Set DJANGO_SETTINGS_MODULE=weatherguard.settings.production on the server.
"""

from .base import *  # noqa: F401, F403

# ---------------------------------------------------------------------------
# Core overrides
# ---------------------------------------------------------------------------

DEBUG = False

# ALLOWED_HOSTS must be explicitly set via the ALLOWED_HOSTS env var in prod.
# base.py already reads it from the environment; no override needed here.

# ---------------------------------------------------------------------------
# Security headers
# ---------------------------------------------------------------------------

# Redirect all HTTP traffic to HTTPS
SECURE_SSL_REDIRECT = True

# Tell browsers to only use HTTPS for 1 year (including subdomains)
SECURE_HSTS_SECONDS = 31_536_000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Prevent browsers from MIME-sniffing the content type
SECURE_CONTENT_TYPE_NOSNIFF = True

# Enable the browser's XSS filter
SECURE_BROWSER_XSS_FILTER = True

# Cookies are only sent over HTTPS
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Prevent the site from being embedded in an iframe (clickjacking protection)
X_FRAME_OPTIONS = 'DENY'

# ---------------------------------------------------------------------------
# Static files — collected to STATIC_ROOT and served by the web server
# ---------------------------------------------------------------------------

# WhiteNoise for efficient static file serving (install separately if needed)
try:
    import whitenoise  # noqa: F401

    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')  # noqa: F405
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Logging — send errors to the console (captured by the process manager)
# ---------------------------------------------------------------------------

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
    },
}
