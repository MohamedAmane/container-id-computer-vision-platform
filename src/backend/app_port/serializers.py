from rest_framework import serializers
from .models import Navire, Conteneur, Pointage
from django.contrib.auth.models import User

# Serializer pour le modèle Navire
class NavireSerializer(serializers.ModelSerializer):
    class Meta:
        model = Navire
        fields = ['id', 'nom'] # On expose l'ID et le nom du navire

# Serializer pour le modèle Conteneur
class ConteneurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conteneur
        fields = ['id', 'id_conteneur', 'navire'] # 'navire' sera l'ID du navire associé

# Serializer pour la CRÉATION d'un Pointage
class PointageSerializer(serializers.ModelSerializer):
    # On indique que le champ 'user' sera fourni par la vue, pas par le front-end.
    # Il est donc en "lecture seule" du point de vue de la requête entrante.
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Pointage
        # On inclut 'user' dans les champs
        fields = ['id', 'user', 'conteneur', 'departement', 'date_pointage']
        read_only_fields = ['date_pointage']

# Un serializer plus riche pour AFFICHER les pointages
# On l'utilisera pour la liste des "derniers pointages"
# Serializer pour AFFICHER les détails d'un Pointage
class PointageDetailSerializer(serializers.ModelSerializer):
    # On remplace les IDs par des représentations textuelles plus lisibles
    conteneur = serializers.StringRelatedField()
    # On ajoute le nom de l'utilisateur qui a fait le pointage
    user = serializers.StringRelatedField()

    class Meta:
        model = Pointage
        # On ajoute 'user' aux champs à afficher
        fields = ['id', 'conteneur', 'user', 'departement', 'date_pointage']


# --- NOUVEAU SERIALIZER POUR LA CRÉATION D'UTILISATEUR ---
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password']
        )
        return user