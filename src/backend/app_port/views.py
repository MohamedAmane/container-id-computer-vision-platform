from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Navire, Conteneur, Pointage
from .serializers import NavireSerializer, ConteneurSerializer, PointageSerializer, PointageDetailSerializer, UserSerializer 
from django.core.files.storage import FileSystemStorage
from django.conf import settings
import os
from .image_processor import detect_container_ids

# --- Vues pour les listes déroulantes (Dropdowns) ---

@api_view(['GET'])
def liste_navires(request):
    """
    Retourne la liste de tous les navires.
    Utilisé pour le premier menu déroulant.
    """
    navires = Navire.objects.all()
    serializer = NavireSerializer(navires, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def liste_conteneurs_par_navire(request, navire_id):
    """
    Retourne la liste des conteneurs pour un navire spécifique.
    Utilisé pour le deuxième menu déroulant (dépendant du premier).
    'navire_id' vient de l'URL.
    """
    try:
        conteneurs = Conteneur.objects.filter(navire_id=navire_id)
        serializer = ConteneurSerializer(conteneurs, many=True)
        return Response(serializer.data)
    except Conteneur.DoesNotExist:
        return Response({"erreur": "Aucun conteneur trouvé pour ce navire"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def liste_departements(request):
    """
    Retourne une liste prédéfinie de départements.
    Utilisé pour le troisième menu déroulant.
    """
    # Pour l'instant, c'est une liste fixe. On pourrait aussi la mettre en base de données plus tard.
    departements = [
        {"id": "Zone A", "nom": "Zone de Stockage A"},
        {"id": "Zone B", "nom": "Zone de Stockage B"},
        {"id": "DEDOUANEMENT", "nom": "Zone de Dédouanement"},
        {"id": "INSPECTION", "nom": "Zone d'Inspection Sanitaire"},
        {"id": "SORTIE", "nom": "Zone de Sortie du Port"},
    ]
    return Response(departements)

# --- Vues pour l'action de pointer et l'affichage ---

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def creer_pointage(request):
    """
    Crée un nouvel enregistrement de pointage.
    C'est l'action principale déclenchée par le bouton "Valider".
    """
    # On passe les données JSON reçues (request.data) à notre serializer
    serializer = PointageSerializer(data=request.data)

    # On vérifie si les données sont valides (le rôle de "garde du corps" du serializer)
    if serializer.is_valid():
        serializer.save(user=request.user) # Si oui, on sauvegarde en base de données
        # On retourne les données qui viennent d'être créées avec un statut de succès
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # Si les données ne sont pas valides, on retourne les erreurs
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def liste_derniers_pointages(request):
    """
    Retourne les 10 derniers pointages pour les afficher dans le tableau de suivi.
    """
    # Le 'ordering' dans le modèle s'assure que les plus récents viennent en premier
    pointages = Pointage.objects.all()[:10]
    # On utilise le serializer de DÉTAIL pour un affichage plus riche
    serializer = PointageDetailSerializer(pointages, many=True)
    return Response(serializer.data)


# --- Vues pour la création de Navires et Conteneurs ---

@api_view(['POST'])
def creer_navire(request):
    """
    Crée un nouveau navire.
    Attend un JSON avec une clé "nom". Ex: {"nom": "MAERSK TRIPLE E"}
    """
    serializer = NavireSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def creer_conteneur(request):
    """
    Crée un nouveau conteneur.
    Attend un JSON avec "id_conteneur" et "navire" (ID du navire).
    Ex: {"id_conteneur": "MAEU1234567", "navire": 1}
    """
    serializer = ConteneurSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pointage_par_image(request):
    """
    Reçoit une image et un ID de navire, détecte l'ID du conteneur,
    le crée si nécessaire, et crée un enregistrement de pointage.
    """
    # 1. Vérifier que les données nécessaires sont présentes
    if 'image' not in request.FILES:
        return Response({'error': 'Aucune image fournie.'}, status=status.HTTP_400_BAD_REQUEST)
    
    navire_id = request.data.get('navire_id')
    if not navire_id:
        return Response({'error': 'ID du navire manquant.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        navire = Navire.objects.get(pk=navire_id)
    except Navire.DoesNotExist:
        return Response({'error': 'Navire non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

    uploaded_image = request.FILES['image']
    
    # 2. Sauvegarder l'image temporairement
    # On crée un dossier 'uploads' à l'intérieur de notre dossier 'media'
    fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'uploads'))
    filename = fs.save(uploaded_image.name, uploaded_image)
    image_path = fs.path(filename)
    
    # 3. Appeler le processeur d'IA pour obtenir l'ID
    detected_ids = detect_container_ids(image_path)
    
    # 4. Nettoyer le fichier temporaire
    fs.delete(filename)

    if not detected_ids:
        return Response({'message': 'Aucun ID de conteneur détecté dans l\'image.'}, status=status.HTTP_200_OK)

    # 5. Traiter le résultat
    container_id_str = detected_ids[0] # On prend le meilleur ID retourné par la fonction

    # On utilise get_or_create pour éviter les doublons.
    # Il retourne l'objet et un booléen 'created' (True si l'objet a été créé).
    conteneur, created = Conteneur.objects.get_or_create(
        id_conteneur=container_id_str,
        defaults={'navire': navire} # Cette valeur n'est utilisée que si on crée le conteneur.
    )

    # 6. Créer le pointage
    # On choisit un département par défaut pour les pointages par image.
    pointage = Pointage.objects.create(
        user=request.user,
        conteneur=conteneur,
        departement="ZONE_SCAN_IMAGE" 
    )
    
    # 7. Renvoyer une réponse de succès au front-end
    response_data = {
        'message': 'Pointage par image réussi.',
        'conteneur_id': conteneur.id_conteneur,
        'conteneur_cree': created,
        'pointage_id': pointage.id
    }
    
    return Response(response_data, status=status.HTTP_201_CREATED)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pointage_de_zone_par_image(request):
    """
    Reçoit une image et un nom de département.
    Détecte l'ID du conteneur, le recherche dans la base de données,
    et crée un nouvel enregistrement de pointage.
    """
    # 1. Vérifier que les données nécessaires sont présentes
    if 'image' not in request.FILES:
        return Response({'error': 'Aucune image fournie.'}, status=status.HTTP_400_BAD_REQUEST)
    
    departement_nom = request.data.get('departement')
    if not departement_nom:
        return Response({'error': 'Nom du département manquant.'}, status=status.HTTP_400_BAD_REQUEST)

    # 2. Sauvegarder l'image temporairement et la traiter
    uploaded_image = request.FILES['image']
    fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'uploads'))
    filename = fs.save(uploaded_image.name, uploaded_image)
    image_path = fs.path(filename)
    
    detected_ids = detect_container_ids(image_path)
    fs.delete(filename) # On nettoie l'image temporaire

    if not detected_ids:
        return Response(
            {'error': 'Aucun ID de conteneur détecté dans l\'image.'}, 
            status=status.HTTP_404_NOT_FOUND
        )

    # 3. Traiter le résultat : trouver le conteneur dans la base de données
    container_id_str = detected_ids[0]
    try:
        conteneur = Conteneur.objects.get(id_conteneur=container_id_str)
    except Conteneur.DoesNotExist:
        return Response(
            {'error': f"Le conteneur '{container_id_str}' n'a pas été trouvé. Veuillez d'abord l'enregistrer."},
            status=status.HTTP_404_NOT_FOUND
        )

    # 4. Créer le nouvel enregistrement de pointage
    pointage = Pointage.objects.create(
        user=request.user,
        conteneur=conteneur,
        departement=departement_nom
    )
    
    # 5. Renvoyer une réponse de succès
    response_data = {
        'message': f'Pointage du conteneur {conteneur.id_conteneur} vers "{departement_nom}" réussi.',
        'pointage_id': pointage.id
    }
    
    return Response(response_data, status=status.HTTP_201_CREATED)


# --- VUE POUR LA CRÉATION D'UTILISATEUR ---

@api_view(['POST'])
def creer_utilisateur(request):
    """
    Crée un nouvel utilisateur.
    """
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({"message": f"Utilisateur {user.username} créé avec succès"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)