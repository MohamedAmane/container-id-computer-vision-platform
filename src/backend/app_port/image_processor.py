# Fichier: app_port/image_processor.py

import torch
import easyocr
import cv2
import pathlib
from pathlib import Path
import platform
import os
from django.conf import settings

# --- BLOC DE CHARGEMENT DES MODÈLES (OPTIMISATION) ---

# Pour éviter de recharger les modèles à chaque appel, ce qui est très lent,
# nous les chargeons une seule fois au démarrage du serveur Django.
# Ils sont stockés dans des variables globales.

print("Chargement des modèles d'IA... Veuillez patienter.")

# Correctif pour Windows
if platform.system() == 'Windows':
    temp = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath

# Chemin vers le modèle YOLOv5 dans notre projet Django
YOLO_MODEL_PATH = os.path.join(settings.BASE_DIR, 'app_port', 'ml_model', 'best.pt')

# Initialisation des variables globales pour les modèles
reader = None
model = None

try:
    device_to_use = 'cuda:0' if torch.cuda.is_available() else 'cpu'
    print(f"Initialisation d'EasyOCR et YOLOv5 sur le périphérique : {device_to_use}")

    reader = easyocr.Reader(['en'], gpu=True if device_to_use != 'cpu' else False)
    model = torch.hub.load('ultralytics/yolov5', 'custom', path=YOLO_MODEL_PATH, device=device_to_use)
    
    print("Modèles d'IA chargés avec succès.")

except Exception as e:
    print(f"ERREUR critique lors du chargement des modèles d'IA : {e}")

# Restauration du correctif
if platform.system() == 'Windows':
    pathlib.PosixPath = temp


def detect_container_ids(image_path):
    """
    Prend le chemin d'une image en entrée, trouve la MEILLEURE plaque (basée sur le ratio d'aspect),
    lance EasyOCR, trie les résultats par position X, et retourne l'ID le plus proche de 11.
    """
    if not model or not reader:
        print("Erreur : Les modèles n'ont pas été chargés correctement.")
        return []

    detected_ids = [] # Pour stocker le texte de la meilleure ROI
    try:
        print(f"--- Traitement de l'image : {image_path} ---")
        
        # L'inférence et le traitement de l'image
        results = model(image_path)
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"  > Erreur : Impossible de lire l'image {image_path}")
            return []

        # ### LOGIQUE 1 : TROUVER LA MEILLEURE BOÎTE (RATIO D'ASPECT) ###
        candidate_boxes = []
        for box in results.xyxy[0]:
            x_min, y_min, x_max, y_max, confidence, class_id = box
            width = x_max - x_min
            height = y_max - y_min
            if height == 0: continue
            aspect_ratio = width / height
            candidate_boxes.append((box, aspect_ratio, confidence))
            print(f"  > Candidat détecté : Confiance {confidence:.2f}, Ratio L/H {aspect_ratio:.2f}")

        if not candidate_boxes:
            print("  > Aucune plaque n'a été détectée par le Modèle 1.")
            return []

        # On choisit la boîte avec le MEILLEUR (plus grand) ratio d'aspect
        best_box_info = max(candidate_boxes, key=lambda item: item[1])
        best_box = best_box_info[0]
        print(f"  > Sélection de la MEILLEURE ROI (Ratio L/H le plus élevé)")
        # ### FIN LOGIQUE 1 ###

        # Découpe la MEILLEURE région d'intérêt (ROI)
        x_min, y_min, x_max, y_max = best_box[:4]
        roi = image[int(y_min):int(y_max), int(x_min):int(x_max)]

        if roi.size == 0:
            print("      > ROI vide, ignorée.")
            return []
        
        #NB: On ne peut pas utiliser cv2_imshow(roi) dans un serveur Django.

        # ### LOGIQUE 2 : TRI HORIZONTAL ###
        print("      > Lancement d'EasyOCR sur la MEILLEURE ROI (avec détails)...")
        # On demande les détails (detail=1) pour avoir les coordonnées
        ocr_result = reader.readtext(roi, detail=1, paragraph=False)

        if ocr_result:
            print(f"      > Texte brut lu (non trié): {ocr_result}")
            
            # 1. Mettre les résultats dans une liste avec leur coordonnée X
            detected_fragments = []
            for (bbox, text, prob) in ocr_result:
                # bbox[0] est le coin [x,y] en haut à gauche. bbox[0][0] est le X.
                x_coordinate = bbox[0][0]
                detected_fragments.append((x_coordinate, text))
            
            # 2. Trier la liste en fonction de la coordonnée X
            detected_fragments.sort(key=lambda item: item[0])
            print(f"      > Fragments triés de gauche à droite: {detected_fragments}")

            # 3. Joindre les fragments triés
            full_text = " ".join([text for x_coord, text in detected_fragments])
            # ### FIN LOGIQUE 2 ###

            # Nettoie le texte assemblé
            cleaned_text = ''.join(filter(str.isalnum, full_text)).upper()

            if cleaned_text:
                print(f"      > Texte nettoyé : {cleaned_text}")
                detected_ids.append(cleaned_text)
            else:
                print("      > Texte nettoyé est vide.")
        else:
            print("      > EasyOCR n'a lu aucun texte dans cette ROI.")
        
    except Exception as e:
        print(f"  > Une erreur est survenue lors du traitement de l'image : {e}")

    # --- DÉBUT LOGIQUE 3 : SÉLECTION FINALE (LA PLUS PROCHE DE 11) ---
    
    if not detected_ids:
        print("\n=> Aucun ID de conteneur (nettoyé) n'a été lu sur cette image.")
        return []

    print(f"\n=> IDs nettoyés détectés dans l'image: {detected_ids}")

    # Calcule le "score" de chaque ID basé sur sa proximité avec la longueur 11
    best_id = min(detected_ids, key=lambda x: abs(len(x) - 11))
    
    print(f"=> Meilleur candidat sélectionné (le plus proche de 11 chars) : {best_id}")
    
    # On retourne une liste contenant UNIQUEMENT ce meilleur ID.
    return [best_id]
    # --- FIN LOGIQUE 3 ---
