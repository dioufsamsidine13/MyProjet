# utilisateurs/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        # --- CORRECTION ---
        # On utilise les noms de champs qui existent VRAIMENT dans le modèle CustomUser
        fields = ["first_name", "last_name","email","phone_number" ,"department", "is_student"]

        widgets = {
            # Ajout des widgets pour les nouveaux champs first_name et last_name
            "first_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Prénom"}),
            "last_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nom"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Adresse e-mail"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "numero de telephone"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "is_student": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({
            "class": "form-control", "placeholder": "Mot de passe"
        })
        self.fields["password2"].widget.attrs.update({
            "class": "form-control", "placeholder": "Confirmer le mot de passe"
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email # Le username interne reste l'email
        if commit:
            user.save()
        return user


# --- FORMULAIRE DE MODIFICATION ---
class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        # On applique la même correction ici pour la cohérence
        fields = ["first_name", "last_name", "email","phone_number", "department", "is_student"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "is_student": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }