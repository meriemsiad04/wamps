from rest_framework import viewsets

from .models import Auteur, Livre, Emprunt
from .permissions import LectureOuConnecte, ConnecteSeulement
from .serializers import AuteurSerializer, LivreSerializer, EmpruntSerializer


class AuteurViewSet(viewsets.ModelViewSet):
    queryset = Auteur.objects.all()
    serializer_class = AuteurSerializer
    permission_classes = [LectureOuConnecte]


class LivreViewSet(viewsets.ModelViewSet):
    queryset = Livre.objects.all()
    serializer_class = LivreSerializer
    permission_classes = [ConnecteSeulement]   # livres : réservés aux utilisateurs connectés


class EmpruntViewSet(viewsets.ModelViewSet):
    queryset = Emprunt.objects.all()
    serializer_class = EmpruntSerializer
    permission_classes = [ConnecteSeulement]
