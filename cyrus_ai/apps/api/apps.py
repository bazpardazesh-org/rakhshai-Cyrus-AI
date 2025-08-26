from django.apps import AppConfig


class ApiConfig(AppConfig):
    """Django AppConfig for the API Gateway.

    Declares metadata about the application and provides a hook for
    initialization code if necessary. The ``name`` attribute follows
    Django's convention of including the full Python path to the app.
    """

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cyrus_ai.apps.api'
    verbose_name = 'API Gateway'
