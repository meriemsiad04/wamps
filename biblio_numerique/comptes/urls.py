"""URL de la nouvelle interface et de l'API d'authentification."""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

# API JWT, montée sous /api/auth/ par le projet
api_urlpatterns = [
    path('inscription/', views.InscriptionView.as_view(), name='api_inscription'),
    path('connexion/', views.ConnexionView.as_view(), name='api_connexion'),
    path('rafraichir/', TokenRefreshView.as_view(), name='api_rafraichir'),
    path('moi/', views.MoiView.as_view(), name='api_moi'),
]

# pages HTML ; {'nom': ...} choisit le template
urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('connexion/', views.page, {'nom': 'connexion'}, name='connexion'),
    path('inscription/', views.page, {'nom': 'inscription'}, name='inscription'),
    path('livres/', views.page, {'nom': 'livres'}, name='livres'),
    path('emprunts/', views.page, {'nom': 'emprunts'}, name='emprunts'),
    path('auteurs/', views.page, {'nom': 'auteurs'}, name='auteurs'),
]
