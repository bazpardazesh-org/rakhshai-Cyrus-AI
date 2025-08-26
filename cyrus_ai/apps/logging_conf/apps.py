from django.apps import AppConfig


class LoggingConfConfig(AppConfig):
    """Configuration for structured logging."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.logging_conf'
    verbose_name = 'Logging Configuration'
