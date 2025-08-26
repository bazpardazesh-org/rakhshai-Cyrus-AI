from django.apps import AppConfig


class SchedulerConfig(AppConfig):
    """Configuration for the background task scheduler app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.scheduler'
    verbose_name = 'Scheduler'
