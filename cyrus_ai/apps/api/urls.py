"""URL patterns for the API app.

This module defines the RESTful endpoints exposed by the assistant.
Currently it exposes a single endpoint ``POST /ask/`` for asking
questions. Additional endpoints (e.g. for health checks or admin
operations) could be added here.
"""

from django.urls import path

from .views import ask_view


app_name = 'api'

urlpatterns = [
    path('ask/', ask_view, name='ask'),
]
