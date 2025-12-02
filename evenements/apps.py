from django.apps import AppConfig

class EvenementsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'evenements'  # ← le nom exact du dossier de l’app

# evenements/apps.py
from django.apps import AppConfig

class EvenementsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'evenements'

    def ready(self):
        import evenements.signals
