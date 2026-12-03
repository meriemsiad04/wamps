"""Serializers de l'inscription et de la connexion JWT (TP6, partie 4)."""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Compte


class CompteSerializer(serializers.ModelSerializer):
    """Informations d'un compte (jamais le mot de passe)."""
    role_libelle = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = Compte
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'role_libelle']
        read_only_fields = fields


class InscriptionSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = Compte
        # `role` est volontairement absent : sinon n'importe qui pourrait
        # s'inscrire comme bibliothécaire. L'inscription crée toujours un Lecteur.
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password2']

    def validate(self, data):
        if data['password'] != data.pop('password2'):
            raise serializers.ValidationError(
                {'password2': 'Les deux mots de passe ne correspondent pas.'})
        # applique AUTH_PASSWORD_VALIDATORS de settings.py
        candidat = Compte(**{k: v for k, v in data.items() if k != 'password'})
        try:
            validate_password(data['password'], candidat)
        except DjangoValidationError as erreur:
            raise serializers.ValidationError({'password': erreur.messages})
        return data

    def create(self, validated_data):
        return Compte.objects.create_user(**validated_data)


class ConnexionSerializer(TokenObtainPairSerializer):
    """Ajoute le rôle dans le jeton et les infos du compte dans la réponse."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['role'] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)          # {'access': ..., 'refresh': ...}
        data['compte'] = CompteSerializer(self.user).data
        return data
