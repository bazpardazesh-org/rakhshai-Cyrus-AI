from django.apps import AppConfig


class CrawlerConfig(AppConfig):
    """Configuration for the web crawler app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.crawler'
    verbose_name = 'Web Crawler'
