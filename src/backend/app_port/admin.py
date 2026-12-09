from django.contrib import admin
from .models import Navire, Conteneur, Pointage

# Pour une meilleure lisibilité dans l'admin, on peut personnaliser l'affichage.

@admin.register(Navire)
class NavireAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    search_fields = ('nom',)

@admin.register(Conteneur)
class ConteneurAdmin(admin.ModelAdmin):
    # Affiche ces colonnes dans la liste des conteneurs
    list_display = ('id_conteneur', 'navire')
    # Ajoute une barre de recherche
    search_fields = ('id_conteneur',)
    # Ajoute un filtre par navire sur le côté
    list_filter = ('navire',)

@admin.register(Pointage)
class PointageAdmin(admin.ModelAdmin):
    # On utilise des fonctions pour obtenir les informations des modèles liés
    list_display = ('get_conteneur_id', 'get_navire_nom', 'departement', 'date_pointage')
    list_filter = ('departement', 'date_pointage')

    # Permet d'afficher l'ID du conteneur dans la liste
    def get_conteneur_id(self, obj):
        return obj.conteneur.id_conteneur
    get_conteneur_id.short_description = 'Conteneur ID' # Nom de la colonne

    # Permet d'afficher le nom du navire associé au conteneur
    def get_navire_nom(self, obj):
        return obj.conteneur.navire.nom
    get_navire_nom.short_description = 'Navire' # Nom de la colonne