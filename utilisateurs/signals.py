# utilisateurs/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group, Permission
from .models import CustomUser

@receiver(post_save, sender=CustomUser)
def assign_default_group(sender, instance, created, **kwargs):
    if created:
        if instance.is_student:
            group, _ = Group.objects.get_or_create(name='Etudiant')
        else:
            group, _ = Group.objects.get_or_create(name='Admin')
        instance.groups.add(group)
