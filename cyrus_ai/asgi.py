"""ASGI config for Cyrus AI project.

This module exposes the ASGI callable as a module-level variable named
``application``. Django's documentation on ASGI deployment provides
more information on this file and its usage.
"""

import os

from django.core.asgi import get_asgi_application

# Set the default settings module for the 'asgi' command-line program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cyrus_ai.settings')

# Create the ASGI application callable.
application = get_asgi_application()

