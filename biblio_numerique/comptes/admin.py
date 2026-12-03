"""Gestion des comptes dans /admin/ (c'est ici qu'on nomme un bibliothécaire)."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Compte


@admin.register(Compte)
class CompteAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'is_staff', 'is_active']
    list_filter = ['role', 'is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (('Rôle', {'fields': ['role']}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Rôle', {'fields': ['email', 'role']}),)

    def save_related(self, request, form, formsets, change):
        # l'admin réécrit les groupes après save() : on réapplique celui du rôle
        super().save_related(request, form, formsets, change)
        form.instance.synchroniser_groupe()
