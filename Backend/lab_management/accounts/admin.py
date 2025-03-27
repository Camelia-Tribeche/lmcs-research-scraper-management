from django.contrib import admin
from .models import Utilisateur,Chercheur, Publication, Conf_journal

admin.site.register(Utilisateur)
admin.site.register(Chercheur)
admin.site.register(Publication)
admin.site.register(Conf_journal)
