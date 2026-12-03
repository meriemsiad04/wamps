"""Modèle utilisateur personnalisé (TP6, partie 2)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import Group, PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models
from django.utils import timezone

from .roles import GROUPE_PAR_ROLE, Role


class CompteManager(BaseUserManager):
    """Fabrique les comptes : Django l'utilise pour `createsuperuser`."""

    use_in_migrations = True

    def create_user(self, username, email='', password=None, **extra_fields):
        if not username:
            raise ValueError("Le nom d'utilisateur est obligatoire.")
        compte = self.model(
            username=self.model.normalize_username(username),
            email=self.normalize_email(email),
            **extra_fields,
        )
        compte.set_password(password)   # le mot de passe est haché, jamais stocké en clair
        compte.save(using=self._db)     # save() associe aussi le groupe du rôle
        return compte

    def create_superuser(self, username, email='', password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        # un administrateur est par défaut bibliothécaire
        extra_fields.setdefault('role', Role.BIBLIOTHECAIRE)
        if not (extra_fields['is_staff'] and extra_fields['is_superuser']):
            raise ValueError('Un superutilisateur doit avoir is_staff=True et is_superuser=True.')
        return self.create_user(username, email, password, **extra_fields)


class Compte(AbstractBaseUser, PermissionsMixin):
    """
    Remplace le modèle User de Django (AUTH_USER_MODEL = 'comptes.Compte').
    AbstractBaseUser fournit le mot de passe, PermissionsMixin les groupes et permissions.
    """

    username = models.CharField("nom d'utilisateur", max_length=150, unique=True,
                                validators=[UnicodeUsernameValidator()])
    email = models.EmailField('adresse e-mail', blank=True)
    first_name = models.CharField('prénom', max_length=150, blank=True)
    last_name = models.CharField('nom', max_length=150, blank=True)
    role = models.CharField('rôle', max_length=20, choices=Role.choices, default=Role.LECTEUR)
    is_active = models.BooleanField('actif', default=True)
    is_staff = models.BooleanField("accès à l'administration", default=False)
    date_joined = models.DateTimeField("date d'inscription", default=timezone.now)

    objects = CompteManager()

    USERNAME_FIELD = 'username'     # champ utilisé pour se connecter
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['email']     # demandés en plus par createsuperuser

    class Meta:
        verbose_name = 'compte'

    def __str__(self):
        return self.username

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.synchroniser_groupe()  # il faut un id avant de toucher aux groupes

    def synchroniser_groupe(self):
        """Place le compte dans le groupe de son rôle et le retire de l'autre."""
        nom_voulu = GROUPE_PAR_ROLE[self.role]
        groupe, _ = Group.objects.get_or_create(name=nom_voulu)
        autres = [nom for nom in GROUPE_PAR_ROLE.values() if nom != nom_voulu]
        self.groups.remove(*Group.objects.filter(name__in=autres))
        self.groups.add(groupe)
