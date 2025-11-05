from svgpathtools import svg2paths, Line, CubicBezier
import json
import numpy as np

# --- PARAMÈTRES CLÉS ---
# Distance minimale entre les points en pixels (similaire à 'sampling_rate')
MIN_DISTANCE = 5 
# --- FIN PARAMÈTRES CLÉS ---

def extract_animated_points(svg_file_path: str, min_distance: float) -> list:
    """
    Extrait une liste de points uniformément espacés à partir de tous les chemins d'un SVG.
    Ajoute des marqueurs 'pen_up' pour les sauts entre les sous-chemins.
    """
    try:
        # 1. Charger les chemins SVG
        paths, attributes = svg2paths(svg_file_path)
    except FileNotFoundError:
        print(f"Erreur : Le fichier SVG '{svg_file_path}' est introuvable.")
        return []

    all_points = []

    # Parcourir chaque chemin (objet Path)
    for path_index, path in enumerate(paths):
        # La longueur totale du chemin est utilisée pour déterminer le nombre d'échantillons
        path_length = path.length()
        
        # Le nombre d'échantillons est calculé pour respecter la distance minimale
        num_samples = max(2, int(np.ceil(path_length / min_distance)))
        
        # 2. Échantillonnage uniforme le long du chemin
        # Générer des points t uniformément espacés de 0 à 1
        t_values = np.linspace(0, 1, num_samples)
        
        # 3. Extraire les coordonnées
        for i, t in enumerate(t_values):
            # path.point(t) renvoie un nombre complexe (x + iy)
            complex_point = path.point(t)
            
            point = {
                "x": round(complex_point.real, 2),
                "y": round(complex_point.imag, 2)
            }
            
            # 4. Gérer les sauts et les levées de stylo (pen_up)
            # Marquer le point précédent comme "pen_up" s'il s'agit d'un nouveau sous-chemin
            # C'est la convention de votre format JSON : pen_up est sur le point AVANT le saut.
            if i == 0 and path_index > 0 and len(all_points) > 0:
                # Marquer la fin du chemin précédent comme un saut
                all_points[-1]["pen_up"] = True
                
            all_points.append(point)

    # Assurer que le dernier point est l'extrémité du dernier segment
    if paths:
        last_seg_end = paths[-1].point(1)
        all_points.append({
            "x": round(last_seg_end.real, 2),
            "y": round(last_seg_end.imag, 2)
        })

    return all_points

# --- EXÉCUTION ---
svg_file = "./docs/img/rotate.svg"
points_list = extract_animated_points(svg_file, MIN_DISTANCE)

# Écriture du fichier JSON
if points_list:
    json_output_file = "animated_points.json"
    json.dump(points_list, open(json_output_file, "w"), indent=2)
    print(f"\n✅ Extraction réussie. {len(points_list)} points écrits dans '{json_output_file}'.")
    print(f"   Distance d'échantillonnage minimale : {MIN_DISTANCE} pixels.")
    # Afficher le début pour vérification
    print("\nDébut du fichier JSON :")
    print(json.dumps(points_list[:5], indent=2))