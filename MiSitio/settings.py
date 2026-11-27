"""
Django settings for MiSitio project.

Configurado para funcionar en local (DEBUG=True por defecto) y en Render
(variables de entorno).
"""

import importlib.util
import os
from pathlib import Path

try:
    import dj_database_url
except ImportError:
    dj_database_url = None

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


# --- Seguridad ---------------------------------------------------------------
# En Render se define SECRET_KEY como variable de entorno. La clave de abajo es
# solo para desarrollo local.
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-clave-insegura-cambiar-en-produccion")

# Local: DEBUG=True. En Render se pone DEBUG=False (ver render.yaml).
DEBUG = env_bool("DEBUG", True)

ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".onrender.com"]
CSRF_TRUSTED_ORIGINS = ["https://*.onrender.com"]

RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")

# Si luego usas un dominio propio: EXTRA_ALLOWED_HOSTS="midominio.com,www.midominio.com"
for host in filter(None, os.environ.get("EXTRA_ALLOWED_HOSTS", "").split(",")):
    host = host.strip()
    ALLOWED_HOSTS.append(host)
    CSRF_TRUSTED_ORIGINS.append(f"https://{host}")

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# --- Aplicación --------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'members.apps.MembersConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
]
if importlib.util.find_spec('whitenoise') is not None:
    MIDDLEWARE.append('whitenoise.middleware.WhiteNoiseMiddleware')  # sirve los archivos estáticos en Render
MIDDLEWARE += [
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'MiSitio.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'MiSitio.wsgi.application'


# --- Base de datos -----------------------------------------------------------
# Si existe DATABASE_URL (Render + PostgreSQL) se usa esa; si no, SQLite local.
if dj_database_url is not None and os.environ.get("DATABASE_URL"):
    DATABASES = {
        'default': dj_database_url.config(
            default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
            conn_max_age=600,
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# --- Archivos estáticos ------------------------------------------------------
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

if importlib.util.find_spec("whitenoise") is not None:
    STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
    }


# --- Correo ------------------------------------------------------------------
# Render (plan gratis) bloquea SMTP, así que en producción se envía con la API
# de Brevo por HTTPS. Ninguna clave va en el código: todo sale de variables de entorno.
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")

# Correo remitente (debe estar verificado en Brevo) y correo que recibe avisos
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", EMAIL_HOST_USER or "no-reply@gasparts.local")
DEFAULT_FROM_EMAIL = SENDER_EMAIL if "<" in SENDER_EMAIL else f"GasParts <{SENDER_EMAIL}>"
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", SENDER_EMAIL)

if BREVO_API_KEY:
    EMAIL_BACKEND = "anymail.backends.brevo.EmailBackend"
    INSTALLED_APPS.append("anymail")
    ANYMAIL = {"BREVO_API_KEY": BREVO_API_KEY}
elif EMAIL_HOST_USER and EMAIL_HOST_PASSWORD:
    # Gmail SMTP: sirve en local, NO en Render gratis
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = 'smtp.gmail.com'
    EMAIL_PORT = 587
    EMAIL_USE_TLS = True
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # imprime en consola

EMAIL_TIMEOUT = 10

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
