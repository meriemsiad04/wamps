from django.utils import timezone
from rest_framework import serializers
from .models import Auteur, Livre, Emprunt


class AuteurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Auteur
        fields = '__all__'


class LivreSerializer(serializers.ModelSerializer):
    # champ en lecture seule pour afficher le nom de l'auteur dans l'interface
    auteur_nom = serializers.StringRelatedField(source='auteur', read_only=True)

    class Meta:
        model = Livre
        fields = '__all__'


class EmpruntSerializer(serializers.ModelSerializer):
    # champs en lecture seule pour afficher le livre et son auteur
    livre_titre = serializers.CharField(source='livre.titre', read_only=True)
    auteur_nom = serializers.StringRelatedField(source='livre.auteur', read_only=True)

    class Meta:
        model = Emprunt
        fields = '__all__'
        # TP6 : ces champs sont remplis par le serveur (voir EmpruntViewSet)
        read_only_fields = ['lecteur', 'nom_lecteur', 'date_emprunt', 'retourne']

    def validate_date_retour(self, valeur):
        if valeur < timezone.localdate():
            raise serializers.ValidationError("La date de retour ne peut pas être dans le passé.")
        return valeur
