from django.urls import path
from . import views

urlpatterns = [

    # --- URLs pour les Utilisateurs ---
    path('signup/', views.creer_utilisateur, name='creer-utilisateur'),
    # --- URLs pour les Navires ---
    path('navires/', views.liste_navires, name='liste-navires'),      # GET pour lister
    path('navires/creer/', views.creer_navire, name='creer-navire'),  # POST pour créer

    # --- NOUVELLE URL POUR LE POINTAGE PAR IMAGE ---
    path('pointage-par-image/', views.pointage_par_image, name='pointage-par-image'),

    # --- URLs pour les Conteneurs ---
    path('conteneurs/creer/', views.creer_conteneur, name='creer-conteneur'), # POST pour créer
    path('navires/<int:navire_id>/conteneurs/', views.liste_conteneurs_par_navire, name='liste-conteneurs-par-navire'), # GET pour lister par navire

    # --- URLs existantes ---
    path('departements/', views.liste_departements, name='liste-departements'),
    path('pointages/', views.creer_pointage, name='creer-pointage'),
    path('pointages/derniers/', views.liste_derniers_pointages, name='liste-derniers-pointages'),

    # --- NOUVELLE URL POUR LE POINTAGE DE ZONE PAR IMAGE ---
    path('pointage-de-zone-par-image/', views.pointage_de_zone_par_image, name='pointage-de-zone-par-image'),
]