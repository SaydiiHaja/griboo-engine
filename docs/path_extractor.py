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
    Détecte les discontinuités (pen lifts) entre segments non connectés
    """
    from svg.path import parse_path
    from svg.path.path import (
        Line, CubicBezier, QuadraticBezier, Arc, Move, Close
    )
    
    # Tolerance for detecting disconnections between segments
    DISCONNECTION_TOLERANCE = 1e-6
    
    points = []
    path = parse_path(path_data)
    
    prev_segment_drew = False  # Track if previous segment actually drew something
    prev_end_point = None  # Track the end point of the previous drawing segment
    
    # Pour chaque segment du path
    for segment in path:
        segment_start = segment.start
        segment_end = segment.end
        
        # Move segments represent pen lifts - they don't draw anything
        # Close segments close a path by drawing back to start, but may represent pen up after
        if isinstance(segment, (Move, Close)):
            # Don't draw anything for Move/Close, but mark that pen should be lifted
            # before the next drawing segment
            prev_segment_drew = False
            if isinstance(segment, Close):
                # Close connects back to start, so update prev_end_point
                prev_end_point = segment_end
            continue
        
        # Check if this is the first drawing segment after a pen lift
        # This happens when:
        # 1. This is the very first segment (prev_segment_drew is False from init)
        # 2. Previous segment was a Move (prev_segment_drew was set to False)
        # 3. There's a disconnection from previous drawing segment
        is_disconnected = not prev_segment_drew
        
        # Also check for spatial discontinuity from previous drawing segment
        if prev_segment_drew and prev_end_point is not None:
            distance = abs(segment_start - prev_end_point)
            if distance > DISCONNECTION_TOLERANCE:
                is_disconnected = True
        
        if isinstance(segment, Line):
            # Ligne droite: interpoler
            start = segment.start
            end = segment.end
            num_points = max(2, int(abs(end - start) / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                point_dict = {"x": int(point.real), "y": int(point.imag)}
                # Mark the first point of a disconnected segment as pen_up
                if i == 0 and is_disconnected:
                    point_dict["pen_up"] = True
                points.append(point_dict)
        
        elif isinstance(segment, (CubicBezier, QuadraticBezier)):
            # Courbe de Bézier: échantillonner
            num_points = max(10, int(segment.length() / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                point_dict = {"x": int(point.real), "y": int(point.imag)}
                # Mark the first point of a disconnected segment as pen_up
                if i == 0 and is_disconnected:
                    point_dict["pen_up"] = True
                points.append(point_dict)
        
        elif isinstance(segment, Arc):
            # Arc: échantillonner
            num_points = max(10, int(segment.length() / sampling_rate))
            for i in range(num_points):
                t = i / (num_points - 1)
                point = segment.point(t)
                point_dict = {"x": int(point.real), "y": int(point.imag)}
                # Mark the first point of a disconnected segment as pen_up
                if i == 0 and is_disconnected:
                    point_dict["pen_up"] = True
                points.append(point_dict)
        
        # Mark that we drew something and update previous end point
        prev_segment_drew = True
        prev_end_point = segment_end
    
    return points


def extract_svg_colors(svg_path):
    """
    Extrait les couleurs de remplissage et de contour d'un SVG.
    Cherche d'abord dans les éléments <path>, puis hérite des éléments parents.
    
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
    
    # Build parent map once for efficiency (only if we have paths)
    parent_map = None
    if paths:
        parent_map = {c: p for p in tree.iter() for c in p}
    
    # Extraire les couleurs du premier path et de ses parents
    if paths:
        path_elem = paths[0]
        
        # D'abord, vérifier les attributs héritables des éléments parents (svg, g, etc.)
        # Remonter l'arbre depuis le path jusqu'à la racine pour collecter les couleurs héritées
        parent_colors = {'fill': None, 'stroke': None}
        current = path_elem
        
        # Chercher les parents jusqu'à la racine using the pre-built map
        while current in parent_map:
            parent = parent_map[current]
            
            # Vérifier les attributs du parent
            parent_fill = parent.get('fill')
            parent_stroke = parent.get('stroke')
            
            # Stocker les couleurs héritées (première trouvée = plus proche)
            if parent_fill and parent_fill != 'none' and not parent_colors['fill']:
                parent_colors['fill'] = parent_fill
            if parent_stroke and parent_stroke != 'none' and not parent_colors['stroke']:
                parent_colors['stroke'] = parent_stroke
            
            # Vérifier le style du parent
            parent_style = parent.get('style', '')
            if parent_style:
                for prop in parent_style.split(';'):
                    if ':' in prop:
                        key, value = prop.split(':', 1)
                        key = key.strip()
                        value = value.strip()
                        if key == 'fill' and value != 'none' and not parent_colors['fill']:
                            parent_colors['fill'] = value
                        elif key == 'stroke' and value != 'none' and not parent_colors['stroke']:
                            parent_colors['stroke'] = value
            
            current = parent
        
        # Maintenant extraire les couleurs du path lui-même (priorité sur les couleurs héritées)
        # Chercher fill sur le path
        fill = path_elem.get('fill')
        if fill and fill != 'none':
            colors['fill'] = fill
        
        # Chercher stroke sur le path
        stroke = path_elem.get('stroke')
        if stroke and stroke != 'none':
            colors['stroke'] = stroke
        
        # Chercher dans le style du path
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
        
        # Appliquer les couleurs héritées si aucune couleur n'est définie sur le path
        if not colors['fill'] and parent_colors['fill']:
            colors['fill'] = parent_colors['fill']
        if not colors['stroke'] and parent_colors['stroke']:
            colors['stroke'] = parent_colors['stroke']
    
    return colors if (colors['fill'] or colors['stroke']) else None


def extract_from_svg(svg_path, sampling_rate=5, reverse=False):
    """
    Extract points from all SVG paths.
    
    Args:
        svg_path: Path to the SVG file
        sampling_rate: Sampling rate for point extraction (pixels between points)
        reverse: Controls animation start point
                 False = start at path beginning (e.g., arrow tail)
                 True = start at path end (e.g., arrow tip)
        
    Returns:
        List of points [{"x": ..., "y": ...}, ...]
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
    
    all_points = []
    
    # Chercher tous les éléments <path>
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
    
    for i, path_elem in enumerate(paths):
        path_data = path_elem.get('d')
        if path_data:
            print(f"  Extraction du path {i+1}...")
            points = parse_svg_path(path_data, sampling_rate)
            all_points.extend(points)
    
    # Reverse the order of points if requested to control animation direction
    # This changes where the animation starts:
    #   - reverse=False: animation starts at path beginning (e.g., arrow tail)
    #   - reverse=True: animation starts at path end (e.g., arrow tip)
    # Useful for: 
    #   - Adapting animation to arrow direction (left/right/curved arrows)
    #   - Controlling signature writing direction
    #   - Making animation follow visual flow naturally
    if reverse:
        all_points = all_points[::-1]
    
    return all_points


def extract_from_png(image_path, sampling_rate=5, reverse=False):
    """
    Extrait les points d'une image PNG/JPG via détection de contours.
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
    
    # Trouver les contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    
    if len(contours) == 0:
        raise ValueError("Aucun contour trouvé dans l'image")
    
    # Prendre le plus grand contour
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Extraire tous les points
    all_points = []
    for point in largest_contour:
        x, y = point[0]
        all_points.append({"x": int(x), "y": int(y)})
    
    # Échantillonner
    sampled_points = all_points[::sampling_rate]
    
    # Reverse points to control animation start direction (same as SVG)
    if reverse:
        sampled_points = sampled_points[::-1]
    
    return sampled_points


def extract_path_points(file_path, sampling_rate=5, reverse=False):
    """
    Extrait les points d'un fichier (PNG, JPG, ou SVG).
    
    Args:
        file_path: Chemin vers le fichier ou URL
        sampling_rate: Échantillonnage (distance entre points)
        reverse: Contrôle le point de départ de l'animation
                 False = début du chemin (ex: queue de flèche)
                 True = fin du chemin (ex: pointe de flèche)
    
    Returns:
        Liste de points [{"x": ..., "y": ...}, ...]
    """
    # Handle URLs with query parameters by extracting the path component
    if isinstance(file_path, str) and (file_path.startswith('http://') or file_path.startswith('https://')):
        # Parse URL to get the path component without query parameters
        parsed_url = urlparse(file_path)
        path_component = unquote(parsed_url.path)
        ext = Path(path_component).suffix.lower()
    else:
        # Regular file path
        path = Path(file_path)
        ext = path.suffix.lower()
    
    print(f"📸 Analyse de: {file_path}")
    print(f"  Format détecté: {ext}")
    
    if ext == '.svg':
        points = extract_from_svg(file_path, sampling_rate, reverse)
    elif ext in ['.png', '.jpg', '.jpeg']:
        points = extract_from_png(file_path, sampling_rate, reverse)
    else:
        raise ValueError(f"Format non supporté: {ext} (supportés: .svg, .png, .jpg)")
    
    if not points:
        raise ValueError("Aucun point extrait")
    
    print(f"\n✅ {len(points)} points extraits")
    print(f"  Premier point: x={points[0]['x']}, y={points[0]['y']}")
    print(f"  Dernier point: x={points[-1]['x']}, y={points[-1]['y']}")
    
    return points


def analyze_endpoints(file_path):
    """
    Analyse et affiche les extrémités du dessin.
    """
    points = extract_path_points(file_path, sampling_rate=1)
    
    if len(points) < 2:
        return
    
    print(f"\n📍 Extrémités du chemin:")
    print(f"  Début: x={points[0]['x']}, y={points[0]['y']}")
    print(f"  Fin: x={points[-1]['x']}, y={points[-1]['y']}")
    
    # Trouver les points aux coins
    xs = [p['x'] for p in points]
    ys = [p['y'] for p in points]
    
    print(f"\n📐 Limites du dessin:")
    print(f"  En haut à gauche: x={min(xs)}, y={min(ys)}")
    print(f"  En bas à droite: x={max(xs)}, y={max(ys)}")


def save_path_config(points, output_file="path_config.json", comment="", colors=None, num_points=None, reversed_path=False):
    """
    Sauvegarde les points au format JSON avec configuration de shape.
    
    Args:
        points: Liste de points [{"x": ..., "y": ...}, ...]
        output_file: Fichier de sortie
        comment: Commentaire à ajouter
        colors: Dict avec 'fill' et 'stroke' colors du SVG
        num_points: Nombre de points extraits (pour référence)
        reversed_path: Si le chemin a été inversé
    """
    output = {
        "_comment": comment or "Path config généré automatiquement",
        "path_config": points
    }
    
    # Ajouter configuration de shape suggérée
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
    
    # Ajouter fill_color si disponible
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
    
    # Vérifier les arguments
    if len(sys.argv) < 2:
        print("Usage: python path_extractor.py <file> [sampling_rate] [--reverse] [--num-points N]")
        print("\nExemples:")
        print("  python path_extractor.py arrow.svg")
        print("  python path_extractor.py arrow.png 5")
        print("  python path_extractor.py arrow.svg 3 --reverse")
        print("  python path_extractor.py arrow.svg 5 --num-points 100")
        print("\nOptions:")
        print("  sampling_rate: Taux d'échantillonnage (défaut: 5)")
        print("  --reverse: Inverser l'ordre des points")
        print("  --num-points N: Limiter à N points (échantillonnage uniforme)")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Parser les arguments
    sampling_rate = 5
    reverse = False
    max_points = None
    
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--reverse':
            reverse = True
        elif arg == '--num-points' and i + 1 < len(sys.argv):
            max_points = int(sys.argv[i + 1])
            i += 1
        elif arg.startswith('--'):
            pass  # Ignorer les options inconnues
        else:
            sampling_rate = int(arg)
        i += 1
    
    # Extraire les points
    try:
        points = extract_path_points(file_path, sampling_rate, reverse)
        original_count = len(points)
        
        # Limiter le nombre de points si demandé
        if max_points and len(points) > max_points:
            step = len(points) / max_points
            points = [points[int(i * step)] for i in range(max_points)]
            print(f"  📉 Échantillonnage: {original_count} → {len(points)} points")
        
        # Analyser
        analyze_endpoints(file_path)
        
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
        
        # Sauvegarder
        output_name = Path(file_path).stem + "_path_config.json"
        comment = f"Extrait de {file_path} (sampling={sampling_rate}"
        if reverse:
            comment += ", reversed"
        if max_points:
            comment += f", limited to {max_points} points"
        comment += ")"
        
        save_path_config(points, output_name, comment, colors, original_count, reverse)
        
        # Aperçu
        print(f"\n📋 Aperçu des 10 premiers points:")
        for i, p in enumerate(points[:10]):
            print(f"  {i+1}. x={p['x']}, y={p['y']}")
        if len(points) > 10:
            print(f"  ... et {len(points) - 10} points de plus")
        
        print(f"\n✨ Configuration shape suggérée incluse dans '{output_name}'!")
        print(f"   Tu peux utiliser 'suggested_shape_config' pour type shape avec couleurs extraites.")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)