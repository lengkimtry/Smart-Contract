from django.apps import AppConfig

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'
    label = 'users'  # Explicitly set the app label
    verbose_name = 'User Management'
    
    def ready(self):
        """Import signals when the app is ready"""
        try:
            from . import signals
        except ImportError:
            # Signals module doesn't exist yet, that's ok
            pass




