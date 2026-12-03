"""Tests du TP6 : JWT, groupes et permissions par rôle."""
from datetime import date, timedelta

from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from gestion.models import Auteur, Emprunt, Livre

from .models import Compte
from .roles import Role

MDP = 'MotDePasse!123'


class BaseTP6(APITestCase):
    def setUp(self):
        self.lecteur = Compte.objects.create_user('lina', password=MDP)
        self.autre = Compte.objects.create_user('karim', password=MDP)
        self.biblio = Compte.objects.create_user('nadia', password=MDP, role=Role.BIBLIOTHECAIRE)
        self.auteur = Auteur.objects.create(nom='Hugo', prenom='Victor', nationality='FR',
                                            date_naissance=date(1802, 2, 26))
        self.livre = self.creer_livre('Les Misérables', '1234567890123')
        self.indispo = self.creer_livre('Hernani', '1234567890124', disponible=False)
        self.retour = (timezone.localdate() + timedelta(days=14)).isoformat()

    def creer_livre(self, titre, isbn, **extra):
        return Livre.objects.create(titre=titre, isbn=isbn, auteur=self.auteur,
                                    date_publication=date(1862, 1, 1), nombre_pages=100, **extra)

    def connecter(self, compte):
        """Vraie connexion JWT, puis envoi du jeton dans les requêtes suivantes."""
        self.client.credentials()
        r = self.client.post(reverse('api_connexion'), {'username': compte.username, 'password': MDP})
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")
        return r.data

    def emprunter(self, livre, **extra):
        return self.client.post('/api/emprunts/', {'livre': livre.id, 'date_retour': self.retour, **extra})


class ComptesEtJWTTests(BaseTP6):
    def noms_groupes(self, compte):
        return list(compte.groups.values_list('name', flat=True))

    def test_groupes_et_permissions_crees_a_la_migration(self):
        biblio = Group.objects.get(name='Bibliothécaire')
        lecteur = Group.objects.get(name='Lecteur')
        self.assertTrue(biblio.permissions.filter(codename='delete_livre').exists())
        self.assertFalse(biblio.permissions.filter(codename='add_emprunt').exists())
        self.assertTrue(lecteur.permissions.filter(codename='add_emprunt').exists())
        self.assertFalse(lecteur.permissions.filter(codename='add_livre').exists())

    def test_groupe_suit_le_role(self):
        self.assertEqual(self.noms_groupes(self.lecteur), ['Lecteur'])
        self.lecteur.role = Role.BIBLIOTHECAIRE
        self.lecteur.save()
        self.assertEqual(self.noms_groupes(self.lecteur), ['Bibliothécaire'])

    def test_superutilisateur(self):
        chef = Compte.objects.create_superuser('chef', 'chef@example.com', MDP)
        self.assertTrue(chef.is_staff)
        self.assertEqual(self.noms_groupes(chef), ['Bibliothécaire'])

    def test_admin_garde_le_groupe_du_role(self):
        chef = Compte.objects.create_superuser('chef', 'chef@example.com', MDP)
        self.client.force_login(chef)
        r = self.client.post(reverse('admin:comptes_compte_add'), {
            'username': 'parAdmin', 'password1': MDP, 'password2': MDP,
            'usable_password': 'true', 'email': '', 'role': Role.BIBLIOTHECAIRE})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.noms_groupes(Compte.objects.get(username='parAdmin')), ['Bibliothécaire'])

    def test_inscription_cree_toujours_un_lecteur(self):
        r = self.client.post(reverse('api_inscription'), {
            'username': 'nouveau', 'password': MDP, 'password2': MDP, 'role': Role.BIBLIOTHECAIRE})
        self.assertEqual(r.status_code, 201)
        compte = Compte.objects.get(username='nouveau')
        self.assertEqual(self.noms_groupes(compte), ['Lecteur'])
        self.assertNotIn('password', r.data)
        self.assertTrue(compte.check_password(MDP))

    def test_inscription_refusee(self):
        for mdp, confirmation in (('123', '123'), (MDP, 'different')):
            r = self.client.post(reverse('api_inscription'),
                                 {'username': 'x', 'password': mdp, 'password2': confirmation})
            self.assertEqual(r.status_code, 400)

    def test_connexion_rafraichissement_et_profil(self):
        data = self.connecter(self.lecteur)
        self.assertEqual(data['compte']['role'], 'lecteur')
        self.assertEqual(self.client.get(reverse('api_moi')).data['username'], 'lina')
        r = self.client.post(reverse('api_rafraichir'), {'refresh': data['refresh']})
        self.assertIn('access', r.data)

    def test_acces_sans_jeton_ou_mauvais_mot_de_passe(self):
        for url in ('/api/livres/', '/api/emprunts/', reverse('api_moi')):
            self.assertEqual(self.client.get(url).status_code, 401, url)
        self.assertEqual(self.client.get('/api/auteurs/').status_code, 200)
        r = self.client.post(reverse('api_connexion'), {'username': 'lina', 'password': 'faux'})
        self.assertEqual(r.status_code, 401)

    def test_pages(self):
        for nom in ('accueil', 'connexion', 'inscription', 'livres', 'emprunts', 'auteurs'):
            r = self.client.get(reverse(nom))
            self.assertTemplateUsed(r, f'comptes/ui/{nom}.html')


class PermissionsBibliothecaireTests(BaseTP6):
    def setUp(self):
        super().setUp()
        self.connecter(self.biblio)

    def test_gere_les_livres(self):
        self.assertEqual(len(self.client.get('/api/livres/').data), 2)   # liste complète
        r = self.client.post('/api/livres/', {
            'titre': 'Notre-Dame', 'isbn': '9782070413088', 'date_publication': '1831-01-14',
            'nombre_pages': 940, 'auteur': self.auteur.id, 'disponible': True})
        self.assertEqual(r.status_code, 201)
        url = f"/api/livres/{r.data['id']}/"
        self.assertEqual(self.client.patch(url, {'titre': 'Autre'}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_voit_tous_les_emprunts_mais_ne_peut_pas_emprunter(self):
        for compte in (self.lecteur, self.autre):
            Emprunt.objects.create(lecteur=compte, nom_lecteur=compte.username, livre=self.indispo,
                                   date_emprunt=date(2026, 1, 1), date_retour=date(2026, 2, 1))
        self.assertEqual(len(self.client.get('/api/emprunts/').data), 2)
        self.assertEqual(self.emprunter(self.livre).status_code, 403)


class PermissionsLecteurTests(BaseTP6):
    def setUp(self):
        super().setUp()
        self.connecter(self.lecteur)

    def test_livres_en_lecture_seule_et_disponibles(self):
        self.assertEqual([l['titre'] for l in self.client.get('/api/livres/').data], ['Les Misérables'])
        url = f'/api/livres/{self.livre.id}/'
        self.assertEqual(self.client.post('/api/livres/', {}).status_code, 403)
        self.assertEqual(self.client.patch(url, {'titre': 'x'}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertEqual(self.client.post('/api/auteurs/', {}).status_code, 403)

    def test_emprunt(self):
        r = self.emprunter(self.livre, nom_lecteur='quelqu-un', lecteur=self.autre.id)
        self.assertEqual(r.status_code, 201)
        emprunt = Emprunt.objects.get()
        self.assertEqual(emprunt.lecteur, self.lecteur)      # impossible d'emprunter pour un autre
        self.assertEqual(emprunt.nom_lecteur, 'lina')
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)
        self.assertEqual(self.emprunter(self.livre).status_code, 400)

    def test_date_de_retour_passee_refusee(self):
        r = self.client.post('/api/emprunts/', {'livre': self.livre.id, 'date_retour': '2000-01-01'})
        self.assertEqual(r.status_code, 400)

    def test_ne_voit_et_ne_retourne_que_ses_emprunts(self):
        self.emprunter(self.livre)
        url = f'/api/emprunts/{Emprunt.objects.get().id}/'
        self.assertEqual(self.client.patch(url, {}).status_code, 405)
        self.assertEqual(self.client.delete(url).status_code, 405)

        self.connecter(self.autre)
        self.assertEqual(self.client.get('/api/emprunts/').data, [])
        self.assertEqual(self.client.post(url + 'retourner/').status_code, 404)

        self.connecter(self.lecteur)
        self.assertEqual(len(self.client.get('/api/emprunts/').data), 1)
        self.assertEqual(self.client.post(url + 'retourner/').status_code, 200)
        self.assertEqual(self.client.post(url + 'retourner/').status_code, 400)
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)
