from django.shortcuts import render, redirect
from django.contrib.auth import login,get_backends
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from .forms import CustomUserCreationForm, CustomUserChangeForm


from django.contrib.auth import get_user_model

User = get_user_model()
from django.db import IntegrityError


# views.py
# utilisateurs/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm  # ou CustomUserCreationForm


# utilisateurs/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import login, get_backends # login est l'élément clé
from django.contrib import messages
from django.db import IntegrityError # Pour gérer les erreurs de base de données (si elles surviennent)
# ... autres imports ...

def register_view(request):
    """Inscription d’un nouvel utilisateur."""
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                # 1. Sauvegarde du nouvel utilisateur (hachage du mot de passe inclus)
                user = form.save()
                user.backend = 'django.contrib.auth.backends.ModelBackend'
                # 2. CONNEXION IMMÉDIATE DE L'UTILISATEUR
                # Ceci connecte l'utilisateur à la session juste après l'inscription.
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                
                messages.success(request, "Inscription réussie ! Bienvenue 🎉. Vous êtes maintenant connecté.")
                
                # 3. REDIRECTION VERS LE TABLEAU DE BORD (ou une autre page post-connexion)
                return redirect("utilisateurs:dashboard")
                
            except IntegrityError:
                # Gère les cas où par exemple l'email est déjà pris (si défini comme unique)
                messages.error(request, "Cet email est déjà associé à un compte. Veuillez vous connecter ou réinitialiser votre mot de passe.")
        
        # Si le formulaire n'est pas valide (POST), les messages d'erreurs s'affichent
        # sur le template car la fonction rend le template en fin de vue.
        
    else:
        # Requête GET : afficher le formulaire vide
        form = CustomUserCreationForm()
        
    return render(request, "utilisateurs/register.html", {"form": form})

# ... le reste de vos vues ...



@login_required
def profile_view(request):
    """Affiche et modifie le profil utilisateur."""
    user = request.user
    if request.method == "POST":
        form = CustomUserChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès ✅")
            return redirect("utilisateurs:profile")
        else:
            messages.error(request, "Une erreur est survenue, vérifiez les champs.")
    else:
        form = CustomUserChangeForm(instance=user)
    return render(request, "utilisateurs/profile.html", {"form": form})


class CustomLoginView(LoginView):
    template_name = 'utilisateurs/login.html'
    redirect_authenticated_user = False
    next_page = reverse_lazy('utilisateurs:dashboard')


@login_required
def dashboard(request):
    return render(request, 'dashboard/index.html')
