from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

# Définir le module par défaut pour Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ProjetEvents.settings')

# Créer l'instance de Celery
app = Celery('ProjetEvents')

# Charger la configuration de Django
app.config_from_object('django.conf:settings', namespace='CELERY')

# Découvrir et charger automatiquement les tâches
app.autodiscover_tasks()
