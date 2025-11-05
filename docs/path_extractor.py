import cv2
import numpy as np
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse, unquote
import re


def parse_transform(transform_str):
    """
    Parse SVG transform attribute and return a transformation matrix.
    
    Supports: matrix(), translate(), scale(), rotate()
    Returns a 3x3 transformation matrix in homogeneous coordinates.
    
    Args:
        transform_str: SVG transform attribute string (e.g., "matrix(...)" or "translate(...)")
        
    Returns:
        numpy array: 3x3 transformation matrix
    """
    if not transform_str:
        return np.eye(3)
    
    # Initialize with identity matrix
    matrix = np.eye(3)
    
    # Parse matrix() - matrix(a, b, c, d, e, f)
    # This represents: [a c e]
    #                  [b d f]
    #                  [0 0 1]
    matrix_match = re.search(r'matrix\s*\(\s*([^)]+)\s*\)', transform_str)
    if matrix_match:
        # SVG values can be separated by commas and/or spaces
        values = [float(v.strip()) for v in re.split(r'[,\s]+', matrix_match.group(1).strip()) if v.strip()]
        if len(values) == 6:
            a, b, c, d, e, f = values
            matrix = np.array([
                [a, c, e],
                [b, d, f],
                [0, 0, 1]
            ])
            return matrix
    
    # Parse translate() - translate(tx [ty])
    translate_match = re.search(r'translate\s*\(\s*([^)]+)\s*\)', transform_str)
    if translate_match:
        # SVG values can be separated by commas and/or spaces
        values = [float(v.strip()) for v in re.split(r'[,\s]+', translate_match.group(1).strip()) if v.strip()]
        tx = values[0]
        ty = values[1] if len(values) > 1 else 0
        translate_matrix = np.array([
            [1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]
        ])
        matrix = translate_matrix @ matrix
    
    # Parse scale() - scale(sx [sy])
    scale_match = re.search(r'scale\s*\(\s*([^)]+)\s*\)', transform_str)
    if scale_match:
        # SVG values can be separated by commas and/or spaces
        values = [float(v.strip()) for v in re.split(r'[,\s]+', scale_match.group(1).strip()) if v.strip()]
        sx = values[0]
        sy = values[1] if len(values) > 1 else sx
        scale_matrix = np.array([
            [sx, 0, 0],
            [0, sy, 0],
            [0, 0, 1]
        ])
        matrix = scale_matrix @ matrix
    
    # Parse rotate() - rotate(angle [cx cy])
    rotate_match = re.search(r'rotate\s*\(\s*([^)]+)\s*\)', transform_str)
    if rotate_match:
        # SVG values can be separated by commas and/or spaces
        values = [float(v.strip()) for v in re.split(r'[,\s]+', rotate_match.group(1).strip()) if v.strip()]
        angle_deg = values[0]
        angle_rad = np.deg2rad(angle_deg)
        cos_a = np.cos(angle_rad)
        sin_a = np.sin(angle_rad)
        
        if len(values) >= 3:
            # Rotate around point (cx, cy)
            cx, cy = values[1], values[2]
            # Translate to origin, rotate, translate back
            rotate_matrix = np.array([
                [cos_a, -sin_a, cx - cx * cos_a + cy * sin_a],
                [sin_a, cos_a, cy - cx * sin_a - cy * cos_a],
                [0, 0, 1]
            ])
        else:
            # Rotate around origin
            rotate_matrix = np.array([
                [cos_a, -sin_a, 0],
                [sin_a, cos_a, 0],
                [0, 0, 1]
            ])
        matrix = rotate_matrix @ matrix
    
    return matrix


def apply_transform_to_points(points, transform_matrix):
    """
    Apply a transformation matrix to a list of points.
    
    Args:
        points: List of {"x": x, "y": y} dicts
        transform_matrix: 3x3 transformation matrix
        
    Returns:
        List of transformed points with same format
    """
    if len(points) == 0:
        return points
    
    # Convert points to homogeneous coordinates
    coords = np.array([[p["x"], p["y"], 1] for p in points])
    
    # Apply transformation: (matrix @ coords.T).T
    transformed = (transform_matrix @ coords.T).T
    
    # Convert back to point format, preserving pen_up markers
    result = []
    for i, p in enumerate(points):
        new_point = {
            "x": int(round(transformed[i, 0])),
            "y": int(round(transformed[i, 1]))
        }
        if "pen_up" in p:
            new_point["pen_up"] = p["pen_up"]
        result.append(new_point)
    
    return result


def get_element_transform_chain(element, root):
    """
    Get the cumulative transformation matrix from root to element.
    
    This walks up the parent chain and accumulates all transformations.
    
    Args:
        element: The target XML element
        root: The SVG root element
        
    Returns:
        numpy array: 3x3 cumulative transformation matrix
    """
    # Build parent chain (more efficient than nested iteration)
    parent_map = {child: parent for parent in root.iter() for child in parent}
    
    # Walk up from element to root, collecting transforms
    transforms = []
    current = element
    while current is not None and current != root:
        transform_str = current.get('transform')
        if transform_str:
            transforms.append(parse_transform(transform_str))
        current = parent_map.get(current)
    
    # Combine transforms (apply in reverse order: root to element)
    cumulative = np.eye(3)
    for transform in reversed(transforms):
        cumulative = cumulative @ transform
    
    return cumulative


def parse_svg_path(path_data, sampling_rate=5):
    """
    Parse un path SVG et extrait les points.
    Supporte les commandes M, L, C, Q, A, H, V, Z
    
    Détecte automatiquement les segments déconnectés (pen lifts) et ajoute des marqueurs pen_up.
    """
    from svg.path import parse_path
    from svg.path.path import Line, CubicBezier, QuadraticBezier, Arc, Move
    
    points = []
    path = parse_path(path_data)
    prev_end = None
    
    # Pour chaque segment du path
    for segment in path:
        # Check if this is a Move segment that indicates a pen lift
        # Move segments reposition the pen without drawing (start == end)
        # The destination becomes the start point of the next drawing segment
        if isinstance(segment, Move):
            # Move segments indicate a pen lift - mark the previous point if it exists
            if points:
                # Mark the last point as a pen_up point (pen lifts after this point)
                points[-1]["pen_up"] = True
            # Update prev_end to the Move destination for continuity checking
            # The next drawing segment will automatically start at this position
            prev_end = segment.end
            continue
        
        # For drawing segments, check if there's a discontinuity
        # This handles cases where Move segments might be missing but there's still a jump
        if prev_end is not None and abs(segment.start - prev_end) > 0.1:
            # Discontinuity detected - mark pen lift
            if points:
                points[-1]["pen_up"] = True
        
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
        
        # Update prev_end for next iteration
        prev_end = segment.end
    
    return points


def extract_svg_colors(svg_path):
    """
    Extrait les couleurs de remplissage et de contour d'un SVG.
    
    Returns:
        dict: {'fill': color, 'stroke': color, 'has_fill_rule': bool}
        Returns None only if no styling information is found
    """
    tree = ET.parse(svg_path)
    root = tree.getroot()
    
    colors = {'fill': None, 'stroke': None, 'has_fill_rule': False}
    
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
                    elif key == 'fill-rule':
                        # If fill-rule is set, the shape should be filled even without explicit fill color
                        colors['has_fill_rule'] = True
        
        # If no explicit fill but has fill-rule, default to black fill
        if colors['has_fill_rule'] and not colors['fill']:
            colors['fill'] = '#000000'
        
        # If no explicit stroke but shape needs to be drawn, default to black stroke
        if not colors['stroke'] and not colors['fill']:
            colors['stroke'] = '#000000'
    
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
            
            # Apply transformations from parent elements
            transform_matrix = get_element_transform_chain(path_elem, root)
            if not np.allclose(transform_matrix, np.eye(3)):
                print(f"    🔄 Application des transformations SVG...")
                points = apply_transform_to_points(points, transform_matrix)
            
            # If we're adding to existing points and this is not the first path,
            # mark the last point from the previous path with pen_up
            if all_points and points:
                all_points[-1]["pen_up"] = True
            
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


def extract_from_png(image_path, sampling_rate=5, reverse=False, edge_method='canny', 
                     use_advanced_algorithms=True):
    """
    Extrait les points d'une image PNG/JPG via détection de contours.
    
    Args:
        image_path: Chemin vers l'image
        sampling_rate: Taux d'échantillonnage
        reverse: Inverser l'ordre des points
        edge_method: Méthode de détection ('canny', 'sobel', 'log', 'threshold')
        use_advanced_algorithms: Utiliser les algorithmes avancés de lissage
        
    Returns:
        Liste de points extraits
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
    
    # Détection de contours avec algorithmes avancés
    if use_advanced_algorithms:
        try:
            from svg_contour_algorithms import (
                detect_edges_sobel, detect_edges_laplacian_of_gaussian,
                apply_morphological_operations, adaptive_gaussian_blur
            )
            
            # Appliquer un flou adaptatif pour réduire le bruit
            gray = adaptive_gaussian_blur(gray, sigma_small=0.5, sigma_large=1.5)
            
            # Choisir la méthode de détection
            if edge_method == 'sobel':
                print(f"  🔍 Utilisation de Sobel pour la détection de contours")
                binary = detect_edges_sobel(gray, threshold=128)
            elif edge_method == 'log':
                print(f"  🔍 Utilisation de Laplacian of Gaussian pour la détection de contours")
                binary = detect_edges_laplacian_of_gaussian(gray, sigma=1.4)
            elif edge_method == 'canny':
                print(f"  🔍 Utilisation de Canny pour la détection de contours")
                # Appliquer Gaussian blur puis Canny
                blurred = cv2.GaussianBlur(gray, (5, 5), 0)
                binary = cv2.Canny(blurred, 50, 150)
            else:  # threshold
                _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
            
            # Nettoyer avec opérations morphologiques
            binary = apply_morphological_operations(binary, 'close', kernel_size=3, iterations=2)
            binary = apply_morphological_operations(binary, 'open', kernel_size=3, iterations=1)
            
        except ImportError:
            print(f"  ⚠️ Algorithmes avancés non disponibles, utilisation de la méthode classique")
            _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
    else:
        # Méthode classique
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
    
    # Appliquer les algorithmes avancés de lissage si demandé
    if use_advanced_algorithms and len(sampled_points) > 10:
        try:
            from svg_contour_algorithms import improve_contour_quality
            print(f"  ✨ Application des algorithmes d'amélioration...")
            sampled_points = improve_contour_quality(
                sampled_points, 
                smooth_iterations=2,
                simplify_target=None,  # Pas de simplification supplémentaire
                use_spline=False
            )
        except ImportError:
            pass
    
    # Reverse points to control animation start direction (same as SVG)
    if reverse:
        sampled_points = sampled_points[::-1]
    
    return sampled_points


def extract_path_points(file_path, sampling_rate=5, reverse=False, 
                       edge_method='canny', smooth_contours=True,
                       simplify_target=None):
    """
    Extrait les points d'un fichier (PNG, JPG, ou SVG) avec algorithmes avancés.
    
    Args:
        file_path: Chemin vers le fichier ou URL
        sampling_rate: Échantillonnage (distance entre points)
        reverse: Contrôle le point de départ de l'animation
                 False = début du chemin (ex: queue de flèche)
                 True = fin du chemin (ex: pointe de flèche)
        edge_method: Méthode de détection pour PNG/JPG ('canny', 'sobel', 'log', 'threshold')
        smooth_contours: Appliquer les algorithmes de lissage avancés
        simplify_target: Nombre cible de points après simplification (None = pas de simplification)
    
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
        
        # Appliquer le lissage aux points SVG si demandé
        if smooth_contours and len(points) > 10:
            try:
                from svg_contour_algorithms import improve_contour_quality
                print(f"  ✨ Application des algorithmes d'amélioration SVG...")
                points = improve_contour_quality(
                    points,
                    smooth_iterations=1,  # Moins agressif pour SVG (déjà vectoriel)
                    simplify_target=simplify_target,
                    use_spline=True  # Utiliser Catmull-Rom pour SVG
                )
            except ImportError:
                print(f"  ⚠️ Algorithmes avancés non disponibles")
    elif ext in ['.png', '.jpg', '.jpeg']:
        points = extract_from_png(
            file_path, sampling_rate, reverse, 
            edge_method=edge_method,
            use_advanced_algorithms=smooth_contours
        )
        
        # La simplification est déjà appliquée dans extract_from_png si demandée
        if simplify_target and len(points) > simplify_target:
            try:
                from svg_contour_algorithms import visvalingam_whyatt_simplify
                points = visvalingam_whyatt_simplify(points, simplify_target)
            except ImportError:
                pass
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
        print("Usage: python path_extractor.py <file> [sampling_rate] [options]")
        print("\nExemples:")
        print("  python path_extractor.py arrow.svg")
        print("  python path_extractor.py arrow.png 5")
        print("  python path_extractor.py arrow.svg 3 --reverse")
        print("  python path_extractor.py arrow.svg 5 --num-points 100")
        print("  python path_extractor.py image.png --edge-method sobel --smooth")
        print("\nOptions:")
        print("  sampling_rate: Taux d'échantillonnage (défaut: 5)")
        print("  --reverse: Inverser l'ordre des points")
        print("  --num-points N: Limiter à N points (simplification)")
        print("  --edge-method METHOD: Méthode de détection pour PNG/JPG (canny, sobel, log, threshold)")
        print("  --smooth: Appliquer les algorithmes de lissage avancés")
        print("  --no-smooth: Désactiver le lissage (plus rapide)")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Parser les arguments
    sampling_rate = 5
    reverse = False
    max_points = None
    edge_method = 'canny'
    smooth_contours = True  # Activé par défaut
    
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--reverse':
            reverse = True
        elif arg == '--num-points' and i + 1 < len(sys.argv):
            max_points = int(sys.argv[i + 1])
            i += 1
        elif arg == '--edge-method' and i + 1 < len(sys.argv):
            edge_method = sys.argv[i + 1]
            i += 1
        elif arg == '--smooth':
            smooth_contours = True
        elif arg == '--no-smooth':
            smooth_contours = False
        elif arg.startswith('--'):
            pass  # Ignorer les options inconnues
        else:
            sampling_rate = int(arg)
        i += 1
    
    # Extraire les points
    try:
        points = extract_path_points(
            file_path, sampling_rate, reverse,
            edge_method=edge_method,
            smooth_contours=smooth_contours,
            simplify_target=max_points
        )
        original_count = len(points)
        
        # La simplification est maintenant gérée dans extract_path_points
        # via l'algorithme Visvalingam-Whyatt qui préserve mieux la forme
        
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