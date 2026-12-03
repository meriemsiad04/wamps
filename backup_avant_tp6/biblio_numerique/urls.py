from django.contrib import admin
from django.urls import path, include
from rest_framework import routers

from gestion.views import AuteurViewSet, LivreViewSet, EmpruntViewSet

router = routers.DefaultRouter()
router.register(r'auteurs', AuteurViewSet)
router.register(r'livres', LivreViewSet)
router.register(r'emprunts', EmpruntViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),

    # API REST
    path('api/', include(router.urls)),

    # Authentification (connexion / déconnexion / inscription)
    path('comptes/', include('comptes.urls')),

    # Interface graphique (accueil, auteurs, livres, emprunts)
    path('', include('UI_bibliotheque.urls')),
]
