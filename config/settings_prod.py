"""
UtilitsX 2.0 - Miroute
Configuracao exclusiva de producao.
"""

from .settings import *
from pathlib import Path
import os

DEBUG = False

SECRET_KEY = os.environ["UTILITSX_SECRET_KEY"]

ALLOWED_HOSTS = [
    "utilities.miroutepe.com.br",
    "127.0.0.1",
    "localhost",
]

CSRF_TRUSTED_ORIGINS = [
    "https://utilities.miroutepe.com.br",
]

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

UTILITSX_MEDIA_ENABLED = True

UTILITSX_MEDIA_USER = os.environ.get(
    "UTILITSX_MEDIA_USER", "daniel"
)

UTILITSX_MEDIA_PASSWORD = os.environ[
    "UTILITSX_MEDIA_PASSWORD"
]

MULTIMEDIA_TEMP_ROOT = Path(
    "/var/lib/utilitsx/processing"
)

INSTALLED_APPS = [
    *INSTALLED_APPS,
    "multimedia.apps.MultimediaConfig",
]

MIDDLEWARE = list(MIDDLEWARE)

MIDDLEWARE[1:1] = [
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "config.middleware.MediaDownloaderAccessMiddleware",
]
