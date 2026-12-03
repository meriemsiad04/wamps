from django.conf import settings
from django.db import models

# Create your models here.
#creqtion de les 3 clqsses quteur livre emprnt
#class auteur////////////////////////////////
class Auteur (models.Model):
    nom=models.CharField(max_length=100)
    prenom=models.CharField(max_length=100)
    nationality=models.CharField(max_length=100)
    date_naissance=models.DateField()

    def __str__(self):
        return f"{self.prenom} {self.nom}"

#class livre ________________________
class Livre(models.Model):
    titre = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    date_publication = models.DateField()
    nombre_pages = models.IntegerField()
    auteur = models.ForeignKey(
        Auteur,
        on_delete=models.CASCADE,
        related_name='livres'
    )
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return self.titre
#class Emprunt ___________________________
class Emprunt(models.Model):
    nom_lecteur = models.CharField(max_length=150)
    # TP6 : compte du lecteur, pour que chacun ne voie que ses emprunts.
    # null=True car les emprunts créés avant le TP6 n'ont pas de compte.
    lecteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='emprunts'
    )
    livre = models.ForeignKey(
        Livre,
        on_delete=models.CASCADE,
        related_name='emprunts'
    )
    date_emprunt = models.DateField()
    date_retour = models.DateField()
    retourne = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.nom_lecteur} - {self.livre.titre}"
