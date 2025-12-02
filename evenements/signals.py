# evenements/signals.py
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Event

@receiver(pre_save, sender=Event)
def update_valide_on_approve(sender, instance, **kwargs):
    try:
        obj = sender.objects.get(pk=instance.pk)
        if instance.status == Event.STATUS_APPROVED and obj.status != Event.STATUS_APPROVED:
            instance.valide = True
    except sender.DoesNotExist:
        pass  # New instance, no need to update valide
