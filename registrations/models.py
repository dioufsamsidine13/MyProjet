from django.db import models
from django.conf import settings
from evenements.models import Event

class Registration(models.Model):
    """Lien entre un utilisateur (étudiant) et un événement."""
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="registrations"
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations"
    )
    date_registered = models.DateTimeField(auto_now_add=True)
    confirmed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("participant", "event")
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"

    def __str__(self):
        return f"{self.participant.username} inscrit à {self.event.titre}"

    def confirm(self):
        """Confirmer l'inscription."""
        self.confirmed = True
        self.save()

    def cancel(self):
        """Annuler l'inscription."""
        self.confirmed = False
        self.save()
