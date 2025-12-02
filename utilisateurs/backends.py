from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()

class EmailBackend(ModelBackend):
    """
    Authentifie un utilisateur en utilisant son email et son mot de passe.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # On cherche l'utilisateur par email
            user = User.objects.get(email=username)
        except User.DoesNotExist:
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
