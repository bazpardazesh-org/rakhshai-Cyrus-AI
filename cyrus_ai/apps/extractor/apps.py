from django.apps import AppConfig


class ExtractorConfig(AppConfig):
    """Configuration for the text extraction app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.extractor'
    verbose_name = 'Content Extractor'
