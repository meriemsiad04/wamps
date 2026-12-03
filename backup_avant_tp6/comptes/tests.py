from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from gestion.models import Auteur, Livre


class AuthentificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('membre', password='MotDePasse!123')
        self.admin = User.objects.create_user('chef', password='MotDePasse!123', is_staff=True)
        self.auteur = Auteur.objects.create(nom='Hugo', prenom='Victor', nationality='FR',
                                            date_naissance=date(1802, 2, 26))
        self.livre = Livre.objects.create(titre='Les Misérables', isbn='1234567890123',
                                          date_publication=date(1862, 1, 1), nombre_pages=1500,
                                          auteur=self.auteur)

    def test_pages_publiques(self):
        for name in ('accueil', 'auteurs', 'livres', 'login', 'inscription'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_menu_conditionnel(self):
        r = self.client.get(reverse('accueil'))
        self.assertContains(r, 'Connexion')
        self.assertNotContains(r, 'Déconnexion')
        self.client.login(username='membre', password='MotDePasse!123')
        r = self.client.get(reverse('accueil'))
        self.assertContains(r, 'Déconnexion')
        self.assertContains(r, 'membre')

    def test_emprunts_proteges(self):
        r = self.client.get(reverse('emprunts'))
        self.assertRedirects(r, reverse('login') + '?next=' + reverse('emprunts'))

    def test_connexion_deconnexion(self):
        r = self.client.post(reverse('login'), {'username': 'membre', 'password': 'MotDePasse!123'})
        self.assertRedirects(r, reverse('accueil'))
        self.assertEqual(self.client.get(reverse('emprunts')).status_code, 200)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)  # GET refusé
        self.client.post(reverse('logout'))
        self.assertEqual(self.client.get(reverse('emprunts')).status_code, 302)

    def test_mauvais_mot_de_passe(self):
        r = self.client.post(reverse('login'), {'username': 'membre', 'password': 'faux'})
        self.assertContains(r, 'incorrect')

    def test_inscription(self):
        r = self.client.post(reverse('inscription'), {
            'username': 'nouveau', 'password1': 'UnBonMotDePasse!9', 'password2': 'UnBonMotDePasse!9'})
        self.assertRedirects(r, reverse('accueil'))
        self.assertTrue(User.objects.filter(username='nouveau').exists())
        self.assertContains(self.client.get(reverse('accueil')), 'nouveau')

    def test_session_compteur(self):
        self.client.get(reverse('accueil'))
        self.client.get(reverse('accueil'))
        self.assertEqual(self.client.session['visites'], 2)

    def test_api_permissions(self):
        url = f'/api/livres/{self.livre.id}/'
        # visiteur : lecture seule
        self.assertEqual(self.client.get('/api/livres/').status_code, 200)
        self.assertEqual(self.client.patch(url, {'disponible': False}, content_type='application/json').status_code, 403)
        self.assertEqual(self.client.get('/api/emprunts/').status_code, 403)
        # membre : modification oui, suppression non
        self.client.login(username='membre', password='MotDePasse!123')
        self.assertEqual(self.client.patch(url, {'disponible': False}, content_type='application/json').status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 403)
        # admin : suppression oui
        self.client.login(username='chef', password='MotDePasse!123')
        self.assertEqual(self.client.delete(url).status_code, 204)


class ScenarioTP(TestCase):
    """Les tests demandés par l'énoncé, dans l'ordre."""

    def test_scenario(self):
        User.objects.create_user('membre', password='MotDePasse!123')
        auteur = Auteur.objects.create(nom='Hugo', prenom='Victor', nationality='FR',
                                       date_naissance=date(1802, 2, 26))
        url_ajout = reverse('ajouter_livre')
        url_login = reverse('login')

        # 1. Accueil sans être connecté : le bouton "Connexion" apparaît
        r = self.client.get(reverse('accueil'))
        self.assertContains(r, 'Connexion')
        self.assertNotContains(r, 'Déconnexion')

        # 2. Connexion avec un compte valide
        r = self.client.post(url_login, {'username': 'membre', 'password': 'MotDePasse!123'})
        self.assertRedirects(r, reverse('accueil'))

        # 3. "Ajouter un livre" accessible une fois connecté (et l'ajout fonctionne)
        self.assertEqual(self.client.get(url_ajout).status_code, 200)
        r = self.client.post(url_ajout, {'titre': 'Notre-Dame de Paris', 'isbn': '9782070413088',
                                         'date_publication': '1831-01-14', 'nombre_pages': 940,
                                         'auteur': auteur.id, 'disponible': 'on'})
        self.assertRedirects(r, reverse('livres'))
        self.assertTrue(Livre.objects.filter(titre='Notre-Dame de Paris').exists())

        # 4. Déconnexion puis nouvel accès : redirection vers la page de login
        self.client.post(reverse('logout'))
        r = self.client.get(url_ajout)
        self.assertRedirects(r, f'{url_login}?next={url_ajout}')

        # 5. Variable de session "visites"
        self.client.get(reverse('accueil'))
        r = self.client.get(reverse('accueil'))
        self.assertEqual(self.client.session['visites'], 2)
        self.assertContains(r, '<strong>2</strong>')
