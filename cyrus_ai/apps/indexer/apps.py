from django.apps import AppConfig


class IndexerConfig(AppConfig):
    """Configuration for the document indexer app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.indexer'
    verbose_name = 'Document Indexer'
