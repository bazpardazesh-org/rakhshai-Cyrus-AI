from django.apps import AppConfig


class ConfigConfig(AppConfig):
    """Configuration for the assistant's config app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.config'
    verbose_name = 'Assistant Configuration'
