from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from django.views.decorators.csrf import ensure_csrf_cookie

from .forms import LivreForm


# 4. Gestion de session : compteur de visites propre à chaque visiteur
def accueil(request):
    nb_visites = request.session.get('visites', 0) + 1
    request.session['visites'] = nb_visites
    return render(request, 'bib/accueil.html', {'visites': nb_visites})


@ensure_csrf_cookie
def auteurs(request):
    return render(request, 'bib/auteurs.html')


# 3. Restriction d'accès : pages réservées aux utilisateurs connectés.
# Un visiteur non connecté est redirigé vers la page de login.
@login_required(login_url='login')
@ensure_csrf_cookie
def livres(request):
    return render(request, 'bib/livres.html')


@login_required(login_url='login')
def ajouter_livre(request):
    if request.method == 'POST':
        form = LivreForm(request.POST)
        if form.is_valid():
            livre = form.save()
            messages.success(request, f'Livre « {livre.titre} » ajouté avec succès.')
            return redirect('livres')
    else:
        form = LivreForm()
    return render(request, 'bib/ajouter_livre.html', {'form': form})


@login_required(login_url='login')
@ensure_csrf_cookie
def emprunts(request):
    return render(request, 'bib/emprunts.html')
