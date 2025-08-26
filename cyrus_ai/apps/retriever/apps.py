from django.apps import AppConfig


class RetrieverConfig(AppConfig):
    """Configuration for the hybrid retriever app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.retriever'
    verbose_name = 'Hybrid Retriever'
