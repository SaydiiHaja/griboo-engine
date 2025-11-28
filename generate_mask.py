import cv2
import os
import numpy as np

def generate_mask_by_color(image_path, mask_path):
    """
    Génère un masque binaire en seuillant l'image pour séparer le dessin (sombre) 
    du fond blanc (clair). Le masque résultant a 255 (blanc) pour l'objet 
    et 0 (noir) pour le fond.

    Args:
        image_path (str): Chemin vers l'image source (ex: 'drawing-hand.png').
        mask_path (str): Chemin pour sauvegarder le masque généré.
    """
    print(f"Traitement de l'image source : {image_path}...")
    
    # Lire l'image en couleur
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    
    if img is None:
        print(f"Erreur : Impossible de lire l'image à {image_path}. Vérifiez le chemin.")
        return
    
    # 1. Convertir l'image en niveaux de gris pour simplifier le seuillage
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 2. Appliquer un seuillage inversé (Inverse Binary Threshold)
    # Les pixels ayant une valeur supérieure à 200 (proches du blanc) sont mis à 0 (noir).
    # Les pixels ayant une valeur inférieure à 200 (le dessin) sont mis à 255 (blanc).
    # La valeur 200 peut être ajustée en fonction de la luminosité du dessin.
    threshold_value = 200
    _, mask = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY_INV)
    
    # Sauvegarder le masque
    cv2.imwrite(mask_path, mask)
    print(f"✅ Masque enregistré avec succès à : {mask_path}")

if __name__ == "__main__":
    # --- CONFIGURATION DES CHEMINS ---
    # Assurez-vous que l'image 'drawing-hand.png' est dans le répertoire 'data/images' 
    # ou ajustez ce chemin en conséquence.
    
    base_dir = "data/images"
    source_image_name = "drawing-hand.png" 
    target_mask_name = "generated_hand_mask.png"
    
    source_img_path = os.path.join(base_dir, source_image_name) 
    target_mask_path = os.path.join(base_dir, target_mask_name)
    # --- FIN DE LA CONFIGURATION ---
    
    # Créez le répertoire si celui-ci n'existe pas
    os.makedirs(base_dir, exist_ok=True)

    if os.path.exists(source_img_path):
        generate_mask_by_color(source_img_path, target_mask_path)
    else:
        print(f"❌ Erreur : L'image source est introuvable à {source_img_path}.")
        print("Veuillez vérifier que 'drawing-hand.png' est bien à cet emplacement.")