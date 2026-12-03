from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('auteurs/', views.auteurs, name='auteurs'),
    path('livres/', views.livres, name='livres'),
    path('livres/ajouter/', views.ajouter_livre, name='ajouter_livre'),
    path('emprunts/', views.emprunts, name='emprunts'),
]
