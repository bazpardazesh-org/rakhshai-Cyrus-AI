"""WSGI config for Cyrus AI project.

This module exposes the WSGI callable as a module-level variable named
``application``. Django's documentation on WSGI deployment provides
more information on this file and its usage.
"""

import os

from django.core.wsgi import get_wsgi_application

# Set the default settings module for the 'wsgi' command-line program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cyrus_ai.settings')

# Create the WSGI application callable.
application = get_wsgi_application()

