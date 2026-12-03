from rest_framework import permissions


class LectureOuConnecte(permissions.BasePermission):
    """
    - Lecture (GET, HEAD, OPTIONS) : tout le monde.
    - Ajout / modification : utilisateurs connectés.
    - Suppression : administrateurs (is_staff) uniquement.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method == 'DELETE':
            return bool(request.user and request.user.is_staff)
        return bool(request.user and request.user.is_authenticated)


class ConnecteSeulement(permissions.BasePermission):
    """Tout accès nécessite d'être connecté ; suppression réservée au staff."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method == 'DELETE':
            return request.user.is_staff
        return True
