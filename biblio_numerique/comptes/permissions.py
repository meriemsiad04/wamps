"""
Classes de permission par rôle (TP6, partie 5).

                     Bibliothécaire      Lecteur                 Visiteur
Auteurs : lire       oui                 oui                     oui
Auteurs : écrire     oui                 non                     non
Livres  : lire       tous                disponibles seulement   non
Livres  : écrire     oui                 non                     non
Emprunts: lire       tous                les siens               non
Emprunts: créer      non                 oui                     non
Emprunts: retourner  oui                 les siens               non

Le filtrage « tous / disponibles / les siens » est fait dans get_queryset() des vues.
"""
from rest_framework import permissions

from .roles import GROUPE_BIBLIOTHECAIRE, GROUPE_LECTEUR


def est_bibliothecaire(user):
    return bool(user and user.is_authenticated
                and user.groups.filter(name=GROUPE_BIBLIOTHECAIRE).exists())


def est_lecteur(user):
    return bool(user and user.is_authenticated
                and user.groups.filter(name=GROUPE_LECTEUR).exists())


class EstBibliothecaire(permissions.BasePermission):
    message = 'Action réservée aux bibliothécaires.'

    def has_permission(self, request, view):
        return est_bibliothecaire(request.user)


class EstLecteur(permissions.BasePermission):
    message = 'Action réservée aux lecteurs.'

    def has_permission(self, request, view):
        return est_lecteur(request.user)


class PermissionAuteur(permissions.BasePermission):
    """Lecture publique, écriture réservée aux bibliothécaires."""
    message = 'Seul un bibliothécaire peut modifier les auteurs.'

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return est_bibliothecaire(request.user)


class PermissionLivre(permissions.BasePermission):
    """Lecture pour les deux rôles, écriture réservée aux bibliothécaires."""
    message = 'Seul un bibliothécaire peut ajouter, modifier ou supprimer des livres.'

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return est_bibliothecaire(request.user) or est_lecteur(request.user)
        return est_bibliothecaire(request.user)


class PermissionEmprunt(permissions.BasePermission):
    """Les deux rôles consultent ; seul un lecteur emprunte."""
    message = "Votre rôle n'autorise pas cette action sur les emprunts."

    def has_permission(self, request, view):
        if view.action == 'create':
            return est_lecteur(request.user)
        # list / retrieve / retourner : les deux rôles (le queryset limite le lecteur)
        return est_bibliothecaire(request.user) or est_lecteur(request.user)
