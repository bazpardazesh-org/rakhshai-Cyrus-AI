from django.apps import AppConfig


class EmbedderConfig(AppConfig):
    """Configuration for the embedding model app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.embedder'
    verbose_name = 'Embedding Model'
