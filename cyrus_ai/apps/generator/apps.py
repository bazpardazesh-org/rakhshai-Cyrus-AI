from django.apps import AppConfig


class GeneratorConfig(AppConfig):
    """Configuration for the answer generator app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.generator'
    verbose_name = 'Answer Generator'
