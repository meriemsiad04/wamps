"""API de la bibliothèque, protégée par les rôles de l'application comptes."""
from django.db import transaction
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from comptes.permissions import (PermissionAuteur, PermissionEmprunt,
                                 PermissionLivre, est_bibliothecaire)

from .models import Auteur, Livre, Emprunt
from .serializers import AuteurSerializer, LivreSerializer, EmpruntSerializer


class AuteurViewSet(viewsets.ModelViewSet):
    queryset = Auteur.objects.all()
    serializer_class = AuteurSerializer
    permission_classes = [PermissionAuteur]


class LivreViewSet(viewsets.ModelViewSet):
    queryset = Livre.objects.select_related('auteur')
    serializer_class = LivreSerializer
    permission_classes = [PermissionLivre]       # rôle Bibliothécaire pour écrire

    def get_queryset(self):
        livres = super().get_queryset()
        if est_bibliothecaire(self.request.user):
            return livres                         # liste complète
        return livres.filter(disponible=True)     # lecteur : disponibles seulement


class EmpruntViewSet(mixins.CreateModelMixin,
                     mixins.ListModelMixin,
                     mixins.RetrieveModelMixin,
                     viewsets.GenericViewSet):
    """
    Pas de PUT / PATCH / DELETE : un lecteur ne doit pas pouvoir réécrire un emprunt.
    Le seul changement possible est l'action « retourner ».
    """
    queryset = Emprunt.objects.select_related('livre__auteur')
    serializer_class = EmpruntSerializer
    permission_classes = [PermissionEmprunt]     # rôle Lecteur pour emprunter

    def get_queryset(self):
        emprunts = super().get_queryset().order_by('-date_emprunt', '-id')
        if est_bibliothecaire(self.request.user):
            return emprunts                                 # tous les emprunts
        return emprunts.filter(lecteur=self.request.user)   # lecteur : les siens

    @transaction.atomic
    def perform_create(self, serializer):
        livre = serializer.validated_data['livre']
        # réserve le livre en une seule requête : deux lecteurs simultanés
        # ne peuvent pas emprunter le même exemplaire
        if not Livre.objects.filter(pk=livre.pk, disponible=True).update(disponible=False):
            raise ValidationError({'livre': "Ce livre n'est pas disponible."})
        livre.disponible = False
        # le lecteur et la date viennent du serveur, jamais du formulaire
        serializer.save(lecteur=self.request.user,
                        nom_lecteur=self.request.user.username,
                        date_emprunt=timezone.localdate())

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def retourner(self, request, pk=None):
        """POST /api/emprunts/<id>/retourner/ : rend le livre disponible."""
        emprunt = self.get_object()   # 404 si un lecteur vise l'emprunt d'un autre
        if emprunt.retourne:
            return Response({'detail': 'Ce livre est déjà retourné.'},
                            status=status.HTTP_400_BAD_REQUEST)
        emprunt.retourne = True
        emprunt.date_retour = timezone.localdate()
        emprunt.save(update_fields=['retourne', 'date_retour'])
        Livre.objects.filter(pk=emprunt.livre_id).update(disponible=True)
        return Response(self.get_serializer(emprunt).data)
