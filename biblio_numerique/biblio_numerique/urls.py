from django.contrib import admin
from django.urls import path, include
from rest_framework import routers

from comptes.urls import api_urlpatterns as auth_api_urls
from gestion.views import AuteurViewSet, LivreViewSet, EmpruntViewSet

router = routers.DefaultRouter()
router.register(r'auteurs', AuteurViewSet)
router.register(r'livres', LivreViewSet)
router.register(r'emprunts', EmpruntViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),

    # API d'authentification JWT (TP6) ; avant le routeur
    path('api/auth/', include(auth_api_urls)),

    # API REST
    path('api/', include(router.urls)),

    # Nouvelle interface graphique, dans l'application comptes
    path('', include('comptes.urls')),
]
