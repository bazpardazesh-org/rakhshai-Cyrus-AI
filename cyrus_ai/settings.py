"""Django settings for the Cyrus AI project.

This settings module configures Django for a modular assistant
composed of a number of loosely coupled apps. The configuration is
kept intentionally minimal; most application-specific configuration
resides in the individual app modules or in ``config/defaults.py``.
"""

from __future__ import annotations

import os
from pathlib import Path

from cyrus_ai.apps.config import defaults as config_defaults

# Base directory of the project (the folder containing manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
# In a real deployment this value should be loaded from an environment
# variable or external secrets store. For demonstration purposes a
# placeholder value is used.
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-placeholder')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = bool(int(os.environ.get('DJANGO_DEBUG', '1')))

# Hosts/domain names that are valid for this site. In production this
# should be restricted to the domain name of your deployment.
ALLOWED_HOSTS: list[str] = os.environ.get('DJANGO_ALLOWED_HOSTS', '').split() or [
    'localhost',
    '127.0.0.1',
]

# Application definition
INSTALLED_APPS = [
    # Default Django apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third‑party apps could be added here (e.g. rest_framework)

    # Project apps implementing the assistant functionality
    'cyrus_ai.apps.api',
    'cyrus_ai.apps.normalize',
    'cyrus_ai.apps.embedder',
    'cyrus_ai.apps.vector_store',
    'cyrus_ai.apps.lexical_store',
    'cyrus_ai.apps.crawler',
    'cyrus_ai.apps.extractor',
    'cyrus_ai.apps.indexer',
    'cyrus_ai.apps.retriever',
    'cyrus_ai.apps.generator',
    'cyrus_ai.apps.storage',
    'cyrus_ai.apps.scheduler',
    'cyrus_ai.apps.config',
    'cyrus_ai.apps.logging_conf',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'cyrus_ai.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'cyrus_ai.wsgi.application'

# Database
# https://docs.djangoproject.com/en/stable/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
# https://docs.djangoproject.com/en/stable/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/stable/topics/i18n/

LANGUAGE_CODE = 'fa-ir'

TIME_ZONE = 'Europe/Berlin'

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/stable/howto/static-files/

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'static'

# Default primary key field type
# https://docs.djangoproject.com/en/stable/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Path to the persisted FAISS index. Enables separate locations for
# development and production environments.  The values can be overridden
# via the ``FAISS_INDEX_PATH_DEV`` and ``FAISS_INDEX_PATH_PROD``
# environment variables.
FAISS_INDEX_PATH = os.environ.get(
    'FAISS_INDEX_PATH_DEV' if DEBUG else 'FAISS_INDEX_PATH_PROD',
    config_defaults.FAISS_INDEX_PATH_DEV if DEBUG else config_defaults.FAISS_INDEX_PATH_PROD,
)

# Import logging configuration
try:
    from cyrus_ai.apps.logging_conf.conf import LOGGING  # type: ignore
except Exception:
    LOGGING = {}
