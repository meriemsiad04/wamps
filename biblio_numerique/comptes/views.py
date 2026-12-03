"""
Vues de l'application comptes.

1. API d'authentification JWT (inscription, connexion, profil).
2. Pages de la nouvelle interface. Elles ne contiennent AUCUNE donnée protégée :
   le navigateur n'envoie pas le jeton JWT lors d'une navigation normale, donc c'est
   le JavaScript qui appelle l'API avec le jeton. La sécurité est faite par l'API.
"""
from django.shortcuts import render
from django.views.decorators.http import require_safe
from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import CompteSerializer, ConnexionSerializer, InscriptionSerializer


# ---------- API ----------

class InscriptionView(generics.CreateAPIView):
    """POST /api/auth/inscription/ : crée un compte Lecteur."""
    serializer_class = InscriptionSerializer
    authentication_classes = []                 # un vieux jeton expiré ne doit pas bloquer
    permission_classes = [permissions.AllowAny]


class ConnexionView(TokenObtainPairView):
    """POST /api/auth/connexion/ : renvoie les jetons access et refresh."""
    serializer_class = ConnexionSerializer


class MoiView(generics.RetrieveAPIView):
    """GET /api/auth/moi/ : le compte correspondant au jeton envoyé."""
    serializer_class = CompteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ---------- Pages ----------

@require_safe
def accueil(request):
    # compteur de visites en session (conservé du TP précédent)
    visites = request.session.get('visites', 0) + 1
    request.session['visites'] = visites
    return render(request, 'comptes/ui/accueil.html', {'visites': visites})


@require_safe
def page(request, nom):
    """Affiche une page « coquille » : comptes/ui/<nom>.html."""
    return render(request, f'comptes/ui/{nom}.html')
