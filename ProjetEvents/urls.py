# project/urls.py (Votre fichier principal)

from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from utilisateurs import views as user_views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    
    # 1. Inclusion pour la structure /accounts/login/ /accounts/register/
    path('accounts/', include('utilisateurs.urls')),
    
    # 2. LIGNE PROBLÉMATIQUE : Supprimez cette ligne qui est en double et cause l'avertissement W005
    # path('utilisateurs/', include(('utilisateurs.urls', 'utilisateurs'), namespace='utilisateurs')),
    
    path("evenements/", include("evenements.urls")),
    path("registrations/", include("registrations.urls")),
    path('dashboard/', include('dashboard.urls')),

    #path('dashboard/', include(('dashboard.urls', 'dashboard'), namespace='dashboard')),

]