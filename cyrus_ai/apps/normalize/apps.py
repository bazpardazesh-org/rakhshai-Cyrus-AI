from django.apps import AppConfig


class NormalizeConfig(AppConfig):
    """Configuration for the Normalizer app.

    The normalizer prepares Persian text for processing by the
    retriever and generator. By isolating this functionality in its
    own app we make it easy to swap out or extend normalization logic
    without touching other parts of the system.
    """

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.normalize'
    verbose_name = 'Normalizer'
