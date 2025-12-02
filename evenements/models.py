from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

class Event(models.Model):
    CATEGORIES = [
        ("CONF", "Conférence"),
        ("SOUT", "Soutenance"),
        ("ATEL", "Atelier"),
        ("CULT", "Activité culturelle"),
    ]
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "En attente"),
        (STATUS_APPROVED, "Validé"),
        (STATUS_REJECTED, "Rejeté"),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField(default=timezone.now)
    lieu = models.CharField(max_length=150)
    categorie = models.CharField(max_length=10, choices=CATEGORIES, default="CONF")
    organisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="evenements"
    )
    valide = models.BooleanField(default=False)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING
    )
    raison_rejet = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_recent(self):
        """Retourne True si l'événement a été créé il y a moins de 7 jours."""
        return (timezone.now() - self.created_at) <= timedelta(days=7)

    @property
    def time_since_creation(self):
        """Retourne une chaîne indiquant le temps écoulé depuis la création."""
        delta = timezone.now() - self.created_at
        if delta.days > 0:
            return f"Il y a {delta.days} jour{'s' if delta.days > 1 else ''}"
        hours = delta.seconds // 3600
        if hours > 0:
            return f"Il y a {hours} heure{'s' if hours > 1 else ''}"
        minutes = (delta.seconds // 60) % 60
        return f"Il y a {minutes} minute{'s' if minutes > 1 else ''}"

    def __str__(self):
        return f"{self.titre} ({self.lieu})"

    class Meta:
        ordering = ["-date"]
        verbose_name = "Événement"
        verbose_name_plural = "Événements"
