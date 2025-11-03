import cv2
import numpy as np
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse, unquote

def parse_svg_path(path_data, sampling_rate=5):
    """
    Parse un path SVG et extrait les points.
    Supporte les commandes M, L, C, Q, A, H, V, Z
    """
    from svg.path import parse_path
    from svg.path.path import Line, CubicBezier, QuadraticBezier, Arc
    
    points = []
    path = parse_path(path_data)
    
    # Pour chaque segment du path
    for segment in path:
        if isinstance(segment, Line):
            # Ligne droite: interpoler
            start = segment.start
            end = segment.end
            num_points = max(2, int(abs(end - start) / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                points.append({"x": int(point.real), "y": int(point.imag)})
        
        elif isinstance(segment, (CubicBezier, QuadraticBezier)):
            # Courbe de Bézier: échantillonner
            num_points = max(10, int(segment.length() / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                points.append({"x": int(point.real), "y": int(point.imag)})
        
        elif isinstance(segment, Arc):
            # Arc: échantillonner
            num_points = max(10, int(segment.length() / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                points.append({"x": int(point.real), "y": int(point.imag)})
    
    return points


def extract_svg_colors(svg_path):
    """
    Extrait les couleurs de remplissage et de contour d'un SVG.
    
    Returns:
        dict: {'fill': color, 'stroke': color} ou None si pas de couleurs
    """
    tree = ET.parse(svg_path)
    root = tree.getroot()
    
    colors = {'fill': None, 'stroke': None}
    
    # Chercher tous les éléments <path>
    paths = []
    for ns in ['svg:path', 'path', './/path', './/{http://www.w3.org/2000/svg}path']:
        try:
            paths = root.findall(ns, {'svg': 'http://www.w3.org/2000/svg'})
            if paths:
                break
        except:
            continue
    
    if not paths:
        paths = root.findall('.//path')
    
    if not paths:
        for elem in root.iter():
            if elem.tag.endswith('path'):
                paths.append(elem)
    
    # Extraire les couleurs du premier path
    if paths:
        path_elem = paths[0]
        
        # Chercher fill
        fill = path_elem.get('fill')
        if fill and fill != 'none':
            colors['fill'] = fill
        
        # Chercher stroke
        stroke = path_elem.get('stroke')
        if stroke and stroke != 'none':
            colors['stroke'] = stroke
        
        # Chercher dans le style
        style = path_elem.get('style', '')
        if style:
            for prop in style.split(';'):
                if ':' in prop:
                    key, value = prop.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    if key == 'fill' and value != 'none':
                        colors['fill'] = value
                    elif key == 'stroke' and value != 'none':
                        colors['stroke'] = value
    
    return colors if (colors['fill'] or colors['stroke']) else None


def extract_from_svg(svg_path, sampling_rate=5, reverse=False, multi_path=False):
    """
    Extract points from SVG paths.
    
    Args:
        svg_path: Path to the SVG file
        sampling_rate: Sampling rate for point extraction (pixels between points)
        reverse: Controls animation start point
        multi_path: If True, return list of separate paths
                   If False, concatenate all paths (original behavior)
        
    Returns:
        List of points OR list of lists (if multi_path=True)
    """
    try:
        from svg.path import parse_path
    except ImportError:
        print("❌ La bibliothèque 'svg.path' n'est pas installée.")
        print("   Installe-la avec: pip install svg.path")
        return []
    
    tree = ET.parse(svg_path)
    root = tree.getroot()
    
    # Namespaces SVG
    namespaces = {
        'svg': 'http://www.w3.org/2000/svg',
        '': 'http://www.w3.org/2000/svg'
    }
    
    # Chercher tous les éléments <path>
    paths = []
    for ns in ['svg:path', 'path', './/path', './/{http://www.w3.org/2000/svg}path']:
        try:
            paths = root.findall(ns, namespaces)
            if paths:
                break
        except (AttributeError, KeyError):
            continue
    
    # Fallback: chercher sans namespace
    if not paths:
        paths = root.findall('.//path')
    
    if not paths:
        # Essayer de chercher sans namespaces
        for elem in root.iter():
            if elem.tag.endswith('path'):
                paths.append(elem)
    
    print(f"  Trouvé {len(paths)} path(s) SVG")
    
    if multi_path:
        # Retourner chaque path séparément
        all_paths = []
        for i, path_elem in enumerate(paths):
            path_data = path_elem.get('d')
            if path_data:
                print(f"  Extraction du path {i+1}...")
                points = parse_svg_path(path_data, sampling_rate)
                if reverse:
                    points = points[::-1]
                all_paths.append(points)
        return all_paths
    else:
        # Comportement original: tout concaténer
        all_points = []
        for i, path_elem in enumerate(paths):
            path_data = path_elem.get('d')
            if path_data:
                print(f"  Extraction du path {i+1}...")
                points = parse_svg_path(path_data, sampling_rate)
                all_points.extend(points)
        
        if reverse:
            all_points = all_points[::-1]
        
        return all_points


def extract_from_png_multi(image_path, sampling_rate=5, reverse=False, min_area=100):
    """
    Extrait les points de TOUS les contours séparés d'une image PNG/JPG.
    Chaque composant séparé est traité individuellement.
    
    Args:
        image_path: Chemin vers l'image
        sampling_rate: Taux d'échantillonnage
        reverse: Inverser l'ordre des points
        min_area: Aire minimale pour considérer un contour (élimine le bruit)
    
    Returns:
        Liste de listes de points, un par composant
        [[{x, y}, ...], [{x, y}, ...], ...]
    """
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    
    if img is None:
        raise ValueError(f"Impossible de charger l'image: {image_path}")
    
    # Convertir en niveaux de gris
    if len(img.shape) == 3:
        if img.shape[2] == 4:  # RGBA
            gray = 255 - img[:, :, 3]
        else:  # RGB
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    
    # Binariser
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
    
    # Trouver TOUS les contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    
    if len(contours) == 0:
        raise ValueError("Aucun contour trouvé dans l'image")
    
    print(f"  Trouvé {len(contours)} contour(s)")
    
    # Filtrer par taille et trier par position (gauche à droite, haut en bas)
    valid_contours = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_area:
            # Calculer le centre pour le tri
            M = cv2.moments(cnt)
            if M['m00'] != 0:
                cx = int(M['m10'] / M['m00'])
                cy = int(M['m01'] / M['m00'])
                valid_contours.append((cnt, cx, cy, area))
    
    # Trier par position (haut-gauche vers bas-droite)
    valid_contours.sort(key=lambda x: (x[2], x[1]))  # Tri par (y, x)
    
    print(f"  Contours valides (aire ≥ {min_area}): {len(valid_contours)}")
    
    all_components = []
    
    for i, (contour, cx, cy, area) in enumerate(valid_contours):
        print(f"  Composant {i+1}: aire={area:.0f}, centre=({cx}, {cy})")
        
        # Extraire tous les points
        component_points = []
        for point in contour:
            x, y = point[0]
            component_points.append({"x": int(x), "y": int(y)})
        
        # Échantillonner
        sampled = component_points[::sampling_rate]
        
        # Reverse si demandé
        if reverse:
            sampled = sampled[::-1]
        
        all_components.append(sampled)
    
    return all_components


def extract_from_png(image_path, sampling_rate=5, reverse=False):
    """
    Extrait les points du plus grand contour (comportement original).
    """
    components = extract_from_png_multi(image_path, sampling_rate, reverse, min_area=0)
    if components:
        # Retourner le plus grand composant
        return max(components, key=len)
    return []


def extract_path_points(file_path, sampling_rate=5, reverse=False, multi_component=False):
    """
    Extrait les points d'un fichier (PNG, JPG, ou SVG).
    
    Args:
        file_path: Chemin vers le fichier ou URL
        sampling_rate: Échantillonnage (distance entre points)
        reverse: Inverser l'ordre des points
        multi_component: Si True, retourne liste de composants séparés
                        Si False, retourne un seul chemin (comportement original)
    
    Returns:
        Liste de points OU liste de listes de points (si multi_component=True)
    """
    # Handle URLs with query parameters
    if isinstance(file_path, str) and (file_path.startswith('http://') or file_path.startswith('https://')):
        parsed_url = urlparse(file_path)
        path_component = unquote(parsed_url.path)
        ext = Path(path_component).suffix.lower()
    else:
        path = Path(file_path)
        ext = path.suffix.lower()
    
    print(f"📸 Analyse de: {file_path}")
    print(f"  Format détecté: {ext}")
    
    if ext == '.svg':
        # Pour SVG: utiliser multi_path
        result = extract_from_svg(file_path, sampling_rate, reverse, multi_path=multi_component)
        return result
    elif ext in ['.png', '.jpg', '.jpeg']:
        if multi_component:
            components = extract_from_png_multi(file_path, sampling_rate, reverse)
            return components
        else:
            points = extract_from_png(file_path, sampling_rate, reverse)
            return points
    else:
        raise ValueError(f"Format non supporté: {ext}")


def save_multi_component_config(components, output_file, comment="", colors=None):
    """
    Sauvegarde une configuration multi-composants.
    
    Args:
        components: Liste de listes de points [[{x,y}, ...], ...]
        output_file: Fichier de sortie
        comment: Commentaire
        colors: Couleurs extraites
    """
    output = {
        "_comment": comment or "Configuration multi-composants",
        "num_components": len(components),
        "components": []
    }
    
    total_points = 0
    for i, comp_points in enumerate(components):
        total_points += len(comp_points)
        
        # Configuration pour chaque composant
        comp_config = {
            "component_id": i + 1,
            "num_points": len(comp_points),
            "path_config": comp_points,
            "suggested_shape_config": {
                "type": "shape",
                "shape_config": {
                    "shape": "polygon",
                    "points": [[p["x"], p["y"]] for p in comp_points],
                    "color": colors.get('stroke', '#000000') if colors else '#000000',
                    "stroke_width": 2
                },
                "mode": "draw",
                "skip_rate": 5
            }
        }
        
        if colors and colors.get('fill'):
            comp_config["suggested_shape_config"]["shape_config"]["fill_color"] = colors['fill']
        
        output["components"].append(comp_config)
    
    output["metadata"] = {
        "total_points": total_points,
        "extracted_colors": colors
    }
    
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n💾 Sauvegardé dans: {output_file}")
    print(f"  {len(components)} composants, {total_points} points au total")


def save_path_config(points, output_file="path_config.json", comment="", colors=None, num_points=None, reversed_path=False):
    """
    Sauvegarde les points au format JSON (format original).
    """
    output = {
        "_comment": comment or "Path config généré automatiquement",
        "path_config": points
    }
    
    shape_config = {
        "type": "shape",
        "shape_config": {
            "shape": "polygon",
            "points": [[p["x"], p["y"]] for p in points],
            "color": colors.get('stroke', '#000000') if colors else '#000000',
            "stroke_width": 2
        },
        "mode": "draw",
        "skip_rate": 5
    }
    
    if colors and colors.get('fill'):
        shape_config["shape_config"]["fill_color"] = colors['fill']
    
    output["suggested_shape_config"] = shape_config
    output["metadata"] = {
        "num_points": num_points or len(points),
        "reversed": reversed_path,
        "extracted_colors": colors
    }
    
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n💾 Sauvegardé dans: {output_file}")


# EXEMPLE D'UTILISATION
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python path_extractor.py <file> [sampling_rate] [--reverse] [--multi] [--num-points N]")
        print("\nExemples:")
        print("  # SVG avec 3 triangles séparés → 3 paths distincts")
        print("  python path_extractor.py triangles.svg --multi")
        print("  ")
        print("  # PNG avec formes multiples → composants séparés")
        print("  python path_extractor.py shapes.png --multi")
        print("  ")
        print("  # SVG simple (flèche unique) → 1 seul path")
        print("  python path_extractor.py arrow.svg")
        print("\nOptions:")
        print("  --multi: Garder les paths/composants séparés (pas de fusion)")
        print("  --reverse: Inverser l'ordre des points")
        print("  --num-points N: Limiter à N points par path/composant")
        print("\nDifférence --multi:")
        print("  SANS --multi: Tous les paths sont fusionnés en 1 seul")
        print("  AVEC --multi: Chaque path SVG reste séparé (recommandé pour formes multiples)")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Parser les arguments
    sampling_rate = 5
    reverse = False
    multi_component = False
    max_points = None
    
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--reverse':
            reverse = True
        elif arg == '--multi':
            multi_component = True
        elif arg == '--num-points' and i + 1 < len(sys.argv):
            max_points = int(sys.argv[i + 1])
            i += 1
        elif arg.startswith('--'):
            pass
        else:
            sampling_rate = int(arg)
        i += 1
    
    try:
        # Extraire les couleurs pour les SVG
        colors = None
        if Path(file_path).suffix.lower() == '.svg':
            colors = extract_svg_colors(file_path)
            if colors:
                print(f"\n🎨 Couleurs extraites:")
                if colors.get('fill'):
                    print(f"  Remplissage (fill): {colors['fill']}")
                if colors.get('stroke'):
                    print(f"  Contour (stroke): {colors['stroke']}")
        
        # Extraire
        result = extract_path_points(file_path, sampling_rate, reverse, multi_component)
        
        output_name = Path(file_path).stem + "_path_config.json"
        
        # Mode multi-composants
        if multi_component and isinstance(result, list) and isinstance(result[0], list):
            components = result
            
            # Limiter les points si demandé
            if max_points:
                for i, comp in enumerate(components):
                    if len(comp) > max_points:
                        step = len(comp) / max_points
                        components[i] = [comp[int(j * step)] for j in range(max_points)]
            
            comment = f"Extrait de {file_path} (multi-composants, sampling={sampling_rate}"
            if reverse:
                comment += ", reversed"
            if max_points:
                comment += f", max {max_points} points/composant"
            comment += ")"
            
            save_multi_component_config(components, output_name, comment, colors)
            
            print(f"\n✨ {len(components)} composants extraits!")
            for i, comp in enumerate(components):
                print(f"  Composant {i+1}: {len(comp)} points")
        
        # Mode simple
        else:
            points = result
            original_count = len(points)
            
            # Limiter les points
            if max_points and len(points) > max_points:
                step = len(points) / max_points
                points = [points[int(i * step)] for i in range(max_points)]
                print(f"  📉 Échantillonnage: {original_count} → {len(points)} points")
            
            comment = f"Extrait de {file_path} (sampling={sampling_rate}"
            if reverse:
                comment += ", reversed"
            if max_points:
                comment += f", limited to {max_points} points"
            comment += ")"
            
            save_path_config(points, output_name, comment, colors, original_count, reverse)
            
            print(f"\n✅ {len(points)} points extraits")
            print(f"\n📋 Aperçu des 10 premiers points:")
            for i, p in enumerate(points[:10]):
                print(f"  {i+1}. x={p['x']}, y={p['y']}")
            if len(points) > 10:
                print(f"  ... et {len(points) - 10} points de plus")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)