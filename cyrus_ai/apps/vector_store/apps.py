from django.apps import AppConfig


class VectorStoreConfig(AppConfig):
    """Configuration for the vector store app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.vector_store'
    verbose_name = 'Vector Store'
