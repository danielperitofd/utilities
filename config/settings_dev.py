"""
Configuracoes exclusivas de desenvolvimento.
UtilitsX 2.0 - Miroute
"""

from .settings import *
import os

# ==========================================
# SEGURANCA - AMBIENTE LOCAL
# ==========================================

DEBUG = True

SECRET_KEY = os.environ.get(
    'UTILITSX_DEV_SECRET_KEY',
    'django-insecure-utilitsx-dev-local-only-not-for-production'
)

ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '[::1]',
]

# ==========================================
# BANCO DE DADOS INDEPENDENTE
# ==========================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db_dev.sqlite3',
    }
}

# ==========================================
# LOCALIZACAO
# ==========================================

LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Recife'

USE_I18N = True
USE_TZ = True

# ==========================================
# ARQUIVOS ESTATICOS E MIDIA
# ==========================================

STATIC_ROOT = BASE_DIR / 'staticfiles_dev'

MEDIA_ROOT = BASE_DIR / 'media_dev'

os.makedirs(MEDIA_ROOT / 'uploads', exist_ok=True)
os.makedirs(MEDIA_ROOT / 'converted', exist_ok=True)


# ==========================================
# UTILITSX 2.0 - MULTIMEDIA
# ==========================================

INSTALLED_APPS = [
    *INSTALLED_APPS,
    'multimedia.apps.MultimediaConfig',
]

UTILITSX_MEDIA_ENABLED = True
