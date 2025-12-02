# utilisateurs/models.py

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models

# -----------------------------------------------------
# 1. LE MANAGER CORRIGÉ
# -----------------------------------------------------
class CustomUserManager(UserManager):
    """
    Manager personnalisé pour gérer la création de super-utilisateur.
    Le premier 'email' est passé pour satisfaire le champ 'username' hérité.
    """
    def create_superuser(self, email, password=None, **extra_fields):
        # C'est la ligne de correction critique pour le TypeError
        return super().create_superuser(email, email, password, **extra_fields)

# -----------------------------------------------------
# 2. LE MODÈLE
# -----------------------------------------------------
class CustomUser(AbstractUser):
    """Utilisateur du système : Étudiant ou Admin (enseignant/gestionnaire)"""

    DEPARTMENT_CHOICES = [
        ('INFO', 'Informatique'),
        ('ELEC', 'Électronique'),
        ('ADD', 'Administration'),
        
    ]


    email = models.EmailField(unique=True)

    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name="Numéro de Téléphone"
    )
    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        blank=True,
        null=True
    )

    is_student = models.BooleanField(
        default=True,
        help_text="Cochez si l’utilisateur est un étudiant."
    )

  
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['department']

    
    objects = CustomUserManager()

    def __str__(self):
        role = "Étudiant" if self.is_student else "Admin"
        return f"{self.email} ({role})"
    
    class Meta:
        permissions = [
            ("can_create_event", "Peut créer des événements"),
            ("can_approve_event", "Peut approuver des événements"),
        ]