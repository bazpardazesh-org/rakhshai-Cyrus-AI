from django.apps import AppConfig


class StorageConfig(AppConfig):
    """Configuration for the storage app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.storage'
    verbose_name = 'Storage'
