"""Création automatique des groupes à la migration (TP6, partie 3)."""
from django.apps import AppConfig
from django.db.models.signals import post_migrate


def creer_groupes(sender, using, **kwargs):
    """Crée les groupes Lecteur et Bibliothécaire et leur attribue leurs permissions."""
    # imports locaux : les modèles ne sont pas encore chargés à l'import de apps.py
    from django.contrib.auth.models import Group, Permission

    from .roles import PERMISSIONS_PAR_GROUPE

    for nom_groupe, permissions in PERMISSIONS_PAR_GROUPE.items():
        groupe, _ = Group.objects.using(using).get_or_create(name=nom_groupe)
        objets = [
            permission
            for app_label, codename in permissions
            for permission in Permission.objects.using(using).filter(
                content_type__app_label=app_label, codename=codename)
        ]
        groupe.permissions.set(objets)   # peut être relancé sans créer de doublons


class ComptesConfig(AppConfig):
    name = 'comptes'

    def ready(self):
        # exécuté après chaque `manage.py migrate`
        post_migrate.connect(creer_groupes, sender=self)
