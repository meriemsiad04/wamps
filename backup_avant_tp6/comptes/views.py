from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy


# b. Vue de connexion
class CustomLoginView(LoginView):
    template_name = 'registration/login.html'   # emplacement standard
    redirect_authenticated_user = True          # evite que les utilisateurs connectes voient la page de login
    next_page = reverse_lazy('accueil')         # redirection apres connexion reussie

    # Optionnel : personnalisation du contexte
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Connexion a la bibliotheque"
        return context

    # Identifiants incorrects : on fournit la variable {{ error }} au template
    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(
            form=form,
            error="Nom d'utilisateur ou mot de passe incorrect.",
        ))


login_view = CustomLoginView.as_view()


# c. Vue de deconnexion
def logout_view(request):
    logout(request)
    return redirect('login')


# 7. Amelioration : page d'inscription (UserCreationForm)
def inscription(request):
    if request.user.is_authenticated:
        return redirect('accueil')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accueil')
    else:
        form = UserCreationForm()
    return render(request, 'comptes/inscription.html', {'form': form})
