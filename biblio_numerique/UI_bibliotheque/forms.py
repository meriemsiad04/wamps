from django import forms
from gestion.models import Livre


class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = ['titre', 'isbn', 'date_publication', 'nombre_pages', 'auteur', 'disponible']
        widgets = {
            'date_publication': forms.DateInput(attrs={'type': 'date'}),
        }
