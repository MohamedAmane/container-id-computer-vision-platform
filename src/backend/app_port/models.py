from django.db import models
from django.contrib.auth.models import User


class Navire(models.Model):
    nom = models.CharField(max_length=100, unique=True, help_text="Nom ou identifiant unique du navire")

    def __str__(self):
        return self.nom


class Conteneur(models.Model):
    id_conteneur = models.CharField(max_length=50, unique=True, help_text="Identifiant unique du conteneur (ex: MSCU1234567)")
    navire = models.ForeignKey(Navire, related_name='conteneurs', on_delete=models.CASCADE, help_text="Le navire sur lequel ce conteneur est arrivé")

    def __str__(self):
        return self.id_conteneur


class Pointage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, help_text="L'utilisateur qui a effectué le pointage")

    conteneur = models.ForeignKey(Conteneur, on_delete=models.CASCADE, help_text="Le conteneur qui est pointé")
    departement = models.CharField(max_length=100, help_text="Département ou zone de dépôt du conteneur")
    date_pointage = models.DateTimeField(auto_now_add=True, help_text="Date et heure de l'enregistrement (automatique)")

    class Meta:
        ordering = ['-date_pointage'] # Pour trier les pointages du plus récent au plus ancien

    def __str__(self):
        
        return f"Pointage de {self.conteneur.id_conteneur} vers '{self.departement}' le {self.date_pointage.strftime('%Y-%m-%d %H:%M')}"
