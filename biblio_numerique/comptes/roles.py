"""Les deux rôles de l'application, définis à un seul endroit."""
from django.db import models

GROUPE_LECTEUR = 'Lecteur'
GROUPE_BIBLIOTHECAIRE = 'Bibliothécaire'


class Role(models.TextChoices):
    LECTEUR = 'lecteur', GROUPE_LECTEUR
    BIBLIOTHECAIRE = 'bibliothecaire', GROUPE_BIBLIOTHECAIRE


# valeur du champ Compte.role -> nom du groupe Django
GROUPE_PAR_ROLE = {
    Role.LECTEUR: GROUPE_LECTEUR,
    Role.BIBLIOTHECAIRE: GROUPE_BIBLIOTHECAIRE,
}

# permissions Django données à chaque groupe : (application, codename)
PERMISSIONS_PAR_GROUPE = {
    GROUPE_BIBLIOTHECAIRE: [
        ('gestion', 'view_livre'), ('gestion', 'add_livre'),
        ('gestion', 'change_livre'), ('gestion', 'delete_livre'),
        ('gestion', 'view_emprunt'),
    ],
    GROUPE_LECTEUR: [
        ('gestion', 'view_livre'),
        ('gestion', 'view_emprunt'), ('gestion', 'add_emprunt'),
    ],
}
