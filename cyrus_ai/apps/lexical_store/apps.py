from django.apps import AppConfig


class LexicalStoreConfig(AppConfig):
    """Configuration for the lexical BM25 store app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.lexical_store'
    verbose_name = 'Lexical Store'
