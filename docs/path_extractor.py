import cv2
import numpy as np
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse, unquote
import re
import uuid
import sys
import os

# Add parent directory to path to import polygon_connectivity
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import connectivity analyzer if available
try:
    from polygon_connectivity import analyze_polygon_connectivity, is_polygon_closed, close_polygon
    CONNECTIVITY_ANALYZER_AVAILABLE = True
except ImportError:
    CONNECTIVITY_ANALYZER_AVAILABLE = False

# Constants for path extraction
SUBPATH_DISTANCE_THRESHOLD = 0.01  # Maximum distance to consider segments as connected


def apply_stroke_overlay(root, stroke_width="1px"):
    """
    Apply a stroke (border) overlay to all path elements in the SVG.
    This helps accentuate borders before path extraction.
    
    Args:
        root: The root element of the SVG tree
        stroke_width: The width of the stroke to apply (default: "1px")
    
    Returns:
        The number of paths modified
    """
    paths_modified = 0
    
    for elem in root.iter():
        if elem.tag.endswith('path'):
            # Check if path already has a stroke
            existing_stroke = elem.get('stroke')
            style = elem.get('style', '')
            
            # Parse existing style to check for stroke
            has_stroke_in_style = False
            if style:
                for prop in style.split(';'):
                    if ':' in prop:
                        key, value = prop.split(':', 1)
                        if key.strip() == 'stroke' and value.strip() not in ['none', '']:
                            has_stroke_in_style = True
                            break
            
            # Apply stroke overlay if no stroke exists or if stroke is 'none'
            if not existing_stroke or existing_stroke == 'none':
                if not has_stroke_in_style:
                    # Add stroke attribute
                    elem.set('stroke', '#000000')
                    elem.set('stroke-width', stroke_width)
                    paths_modified += 1
            else:
                # Ensure stroke-width is at least 1px
                existing_width = elem.get('stroke-width', '0')
                try:
                    # Parse numeric value from stroke-width
                    width_value = float(existing_width.replace('px', '').replace('pt', ''))
                    if width_value < 1:
                        elem.set('stroke-width', stroke_width)
                        paths_modified += 1
                except (ValueError, AttributeError):
                    # If parsing fails, set to default
                    elem.set('stroke-width', stroke_width)
                    paths_modified += 1
    
    return paths_modified


def parse_transform(transform_str):
    """Parse SVG transform attribute and return a transformation matrix."""
    if not transform_str:
        return np.eye(3)
    
    matrix = np.eye(3)
    
    # Parse matrix()
    matrix_match = re.search(r'matrix\s*\(\s*([^)]+)\s*\)', transform_str)
    if matrix_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', matrix_match.group(1).strip()) if v.strip()]
        if len(values) == 6:
            a, b, c, d, e, f = values
            matrix = np.array([[a, c, e], [b, d, f], [0, 0, 1]])
            return matrix
    
    # Parse translate()
    translate_match = re.search(r'translate\s*\(\s*([^)]+)\s*\)', transform_str)
    if translate_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', translate_match.group(1).strip()) if v.strip()]
        tx = values[0]
        ty = values[1] if len(values) > 1 else 0
        translate_matrix = np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]])
        matrix = translate_matrix @ matrix
    
    # Parse scale()
    scale_match = re.search(r'scale\s*\(\s*([^)]+)\s*\)', transform_str)
    if scale_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', scale_match.group(1).strip()) if v.strip()]
        sx = values[0]
        sy = values[1] if len(values) > 1 else sx
        scale_matrix = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])
        matrix = scale_matrix @ matrix
    
    # Parse rotate()
    rotate_match = re.search(r'rotate\s*\(\s*([^)]+)\s*\)', transform_str)
    if rotate_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', rotate_match.group(1).strip()) if v.strip()]
        angle_deg = values[0]
        angle_rad = np.deg2rad(angle_deg)
        cos_a = np.cos(angle_rad)
        sin_a = np.sin(angle_rad)
        
        if len(values) >= 3:
            cx, cy = values[1], values[2]
            rotate_matrix = np.array([
                [cos_a, -sin_a, cx - cx * cos_a + cy * sin_a],
                [sin_a, cos_a, cy - cx * sin_a - cy * cos_a],
                [0, 0, 1]
            ])
        else:
            rotate_matrix = np.array([[cos_a, -sin_a, 0], [sin_a, cos_a, 0], [0, 0, 1]])
        matrix = rotate_matrix @ matrix
    
    return matrix


def apply_transform_to_points(points, transform_matrix):
    """Apply transformation matrix to points, preserving metadata."""
    if not points:
        return []

    coords = np.array([[p["x"], p["y"], 1.0] for p in points], dtype=float)
    transformed = (transform_matrix @ coords.T).T

    result = []
    for i, p in enumerate(points):
        new_point = {"x": float(transformed[i, 0]), "y": float(transformed[i, 1])}
        if "pen_up" in p:
            new_point["pen_up"] = p["pen_up"]
        if "path_id" in p:
            new_point["path_id"] = p["path_id"]
        result.append(new_point)
    return result


def get_element_transform_chain(element, root):
    """Build cumulative transform from root to element."""
    parent_map = {child: parent for parent in root.iter() for child in parent}

    chain = []
    cur = element
    while cur is not None:
        t = cur.get('transform')
        if t:
            chain.append(parse_transform(t))
        cur = parent_map.get(cur)

    cumulative = np.eye(3)
    for transform in reversed(chain):
        cumulative = transform @ cumulative
    return cumulative


def simplify_points_rdp(points, epsilon=2.0):
    """
    Simplifie les points avec l'algorithme Ramer-Douglas-Peucker.
    Réduit considérablement le nombre de points tout en préservant la forme.
    Préserve les marqueurs pen_up pour les sous-chemins séparés.
    
    Args:
        points: Liste de points [{"x": ..., "y": ...}, ...]
        epsilon: Distance maximale tolérée (plus grand = plus simple)
                 Recommandé: 1.0-3.0 pour des formes détaillées
                            3.0-10.0 pour des formes plus simples
    """
    if len(points) < 3:
        return points
    
    # Séparer les sous-chemins basés sur les marqueurs pen_up
    subpaths = []
    current_subpath = []
    
    for i, p in enumerate(points):
        if i > 0 and points[i-1].get('pen_up', False):
            # Commencer un nouveau sous-chemin
            if current_subpath:
                subpaths.append(current_subpath)
            current_subpath = [p]
        else:
            current_subpath.append(p)
    
    if current_subpath:
        subpaths.append(current_subpath)
    
    # Simplifier chaque sous-chemin séparément
    result = []
    total_before = len(points)
    
    for subpath_idx, subpath in enumerate(subpaths):
        if len(subpath) < 3:
            result.extend(subpath)
            continue
        
        # Extraire le path_id du premier point (tous les points du subpath ont le même path_id)
        path_id = subpath[0].get("path_id")
        
        # Convertir en format OpenCV
        pts = np.array([[p["x"], p["y"]] for p in subpath], dtype=np.float32)
        
        # Appliquer RDP
        simplified = cv2.approxPolyDP(pts, epsilon, closed=False)
        
        # Reconvertir en préservant la structure et path_id
        for idx, pt in enumerate(simplified):
            p = {"x": float(pt[0][0]), "y": float(pt[0][1])}
            
            # Préserver le path_id si présent
            if path_id is not None:
                p["path_id"] = path_id
            
            # Ajouter pen_up au dernier point du sous-chemin (sauf pour le dernier sous-chemin)
            if idx == len(simplified) - 1 and subpath_idx < len(subpaths) - 1:
                p["pen_up"] = True
            
            result.append(p)
    
    print(f"  📉 Simplification RDP: {total_before} → {len(result)} points ({len(subpaths)} sous-chemins, epsilon={epsilon})")
    return result


def extract_svg_colors(svg_path):
    """Extrait les couleurs de remplissage et de contour d'un SVG."""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    
    colors = {'fill': None, 'stroke': None, 'has_fill_rule': False}
    
    # First, check the root SVG element for default colors
    root_fill = root.get('fill')
    if root_fill and root_fill != 'none':
        colors['fill'] = root_fill
    
    root_stroke = root.get('stroke')
    if root_stroke and root_stroke != 'none':
        colors['stroke'] = root_stroke
    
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
    
    if paths:
        path_elem = paths[0]
        
        # Path-level colors override root-level colors
        fill = path_elem.get('fill')
        if fill and fill != 'none':
            colors['fill'] = fill
        
        stroke = path_elem.get('stroke')
        if stroke and stroke != 'none':
            colors['stroke'] = stroke
        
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
                        colors['has_fill_rule'] = True
        
        if colors['has_fill_rule'] and not colors['fill']:
            colors['fill'] = '#000000'
        
        if not colors['stroke'] and not colors['fill']:
            colors['stroke'] = '#000000'
    
    return colors if (colors['fill'] or colors['stroke']) else None


def extract_svg_viewbox(svg_path):
    """Extrait le viewBox et les dimensions du SVG original."""
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        viewbox_str = root.get('viewBox')
        width = root.get('width')
        height = root.get('height')
        
        viewbox = None
        if viewbox_str:
            parts = viewbox_str.replace(',', ' ').split()
            if len(parts) == 4:
                viewbox = [float(p) for p in parts]
        
        return {
            'viewBox': viewbox,
            'width': width,
            'height': height
        }
    except Exception:
        return None


def extract_from_svg(svg_path, sampling_rate=10, reverse=False, simplify_epsilon=2.0, apply_stroke=True):
    """
    Extrait les points d'un SVG avec simplification automatique.
    Détecte automatiquement les sous-chemins séparés (multiples M commands).
    
    Args:
        sampling_rate: Distance minimale entre points (10-20 recommandé)
        simplify_epsilon: Facteur de simplification RDP (2.0-5.0 recommandé)
        apply_stroke: Appliquer une surcouche de bordure 1px (default: True)
    """
    try:
        from svgpathtools import svg2paths, parse_path, Path as SVGPath
        tree = ET.parse(svg_path)
        root = tree.getroot()
    except ImportError:
        print("⚠️  svgpathtools non disponible")
        return []
    except FileNotFoundError:
        print(f"❌ Fichier SVG introuvable: {svg_path}")
        return []
    
    # Apply 1px stroke overlay to accentuate borders before extraction
    if apply_stroke:
        paths_modified = apply_stroke_overlay(root, stroke_width="1px")
        if paths_modified > 0:
            print(f"  ✨ Appliqué surcouche de bordure 1px sur {paths_modified} path(s)")
    
    paths_and_elements = []
    for elem in root.iter():
        if elem.tag.endswith('path'):
            path_data = elem.get('d')
            if path_data:
                paths_and_elements.append((parse_path(path_data), elem))
    
    if not paths_and_elements:
        print("⚠️  Aucun chemin trouvé")
        return []
    
    print(f"  Trouvé {len(paths_and_elements)} path(s) SVG")
    
    all_points = []
    
    for path_index, (path, path_elem) in enumerate(paths_and_elements):
        path_length = path.length()
        if path_length == 0:
            continue
        
        # Détecter les sous-chemins continus dans ce path
        # svgpathtools crée un Path qui peut contenir plusieurs segments déconnectés
        continuous_groups = []
        current_group = []
        
        for seg_idx, segment in enumerate(path):
            if seg_idx == 0:
                current_group.append(segment)
            else:
                # Vérifier si ce segment est connecté au précédent
                prev_end = path[seg_idx - 1].end
                curr_start = segment.start
                
                # Si la distance est très petite, ils sont connectés
                dist = abs(curr_start - prev_end)
                if dist < SUBPATH_DISTANCE_THRESHOLD:
                    current_group.append(segment)
                else:
                    # Déconnecté - commencer un nouveau groupe
                    if current_group:
                        continuous_groups.append(current_group)
                    current_group = [segment]
        
        if current_group:
            continuous_groups.append(current_group)
        
        print(f"  Extraction du path {path_index+1}... ({len(continuous_groups)} sous-chemins continus)")
        
        # Traiter chaque sous-chemin continu séparément
        for group_idx, group in enumerate(continuous_groups):
            # Créer un nouveau Path pour ce groupe
            subpath = SVGPath(*group)
            
            subpath_length = subpath.length()
            num_samples = max(10, int(np.ceil(subpath_length / sampling_rate)))
            
            print(f"    Sous-chemin {group_idx+1}: longueur {subpath_length:.1f}px, {num_samples} points")
            
            t_values = np.linspace(0, 1, num_samples)
            path_points = []
            
            for i, t in enumerate(t_values):
                complex_point = subpath.point(t)
                point = {
                    "x": float(complex_point.real),
                    "y": float(complex_point.imag),
                    "path_id": path_index  # Track which path element this belongs to
                }
                path_points.append(point)
            
            # Appliquer transformations
            transform_matrix = get_element_transform_chain(path_elem, root)
            if not np.allclose(transform_matrix, np.eye(3)):
                path_points = apply_transform_to_points(path_points, transform_matrix)
            
            # Marquer la fin de ce sous-chemin (sauf pour le tout dernier)
            if len(all_points) > 0:
                all_points[-1]["pen_up"] = True
            
            all_points.extend(path_points)

    # SIMPLIFICATION AVEC RDP
    if simplify_epsilon > 0 and len(all_points) > 20:
        all_points = simplify_points_rdp(all_points, epsilon=simplify_epsilon)
    
    if reverse:
        all_points = all_points[::-1]
    
    # Arrondir à 2 décimales
    final_points = []
    for p in all_points:
        rp = {"x": round(p["x"], 2), "y": round(p["y"], 2)}
        if "pen_up" in p:
            rp["pen_up"] = p["pen_up"]
        if "path_id" in p:
            rp["path_id"] = p["path_id"]
        final_points.append(rp)
        
    return final_points


def extract_from_png(image_path, sampling_rate=10, reverse=False, simplify_epsilon=2.0):
    """Extrait les points d'une image PNG/JPG avec simplification."""
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    
    if img is None:
        raise ValueError(f"Impossible de charger: {image_path}")
    
    # Convertir en niveaux de gris
    if len(img.shape) == 3:
        if img.shape[2] == 4:
            gray = 255 - img[:, :, 3]
        else:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    
    # Détection de contours
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    binary = cv2.Canny(blurred, 50, 150)
    
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(contours) == 0:
        raise ValueError("Aucun contour trouvé")
    
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Extraire avec échantillonnage
    all_points = []
    for i, point in enumerate(largest_contour):
        if i % sampling_rate == 0:  # Échantillonner directement
            x, y = point[0]
            all_points.append({"x": int(x), "y": int(y)})
    
    # Simplification RDP
    if simplify_epsilon > 0 and len(all_points) > 20:
        all_points = simplify_points_rdp(all_points, epsilon=simplify_epsilon)
    
    if reverse:
        all_points = all_points[::-1]
    
    return all_points


def extract_path_points(file_path, sampling_rate=10, reverse=False, simplify_epsilon=2.0, apply_stroke=True, auto_close=False):
    """
    Extrait les points avec simplification automatique.
    
    Args:
        sampling_rate: Distance entre points (10-20 = fluide, 5 = détaillé)
        simplify_epsilon: Simplification RDP (2-5 = équilibré, 0 = désactivé)
        apply_stroke: Appliquer une surcouche de bordure 1px pour SVG (default: True)
        auto_close: Fermer automatiquement les polygones ouverts (default: False)
    """
    if isinstance(file_path, str) and (file_path.startswith('http://') or file_path.startswith('https://')):
        parsed_url = urlparse(file_path)
        path_component = unquote(parsed_url.path)
        ext = Path(path_component).suffix.lower()
    else:
        ext = Path(file_path).suffix.lower()
    
    print(f"📸 Analyse: {file_path}")
    print(f"  Format: {ext}")
    print(f"  Sampling: {sampling_rate}px, Simplification: {simplify_epsilon}")
    
    if ext == '.svg':
        points = extract_from_svg(file_path, sampling_rate, reverse, simplify_epsilon, apply_stroke)
    elif ext in ['.png', '.jpg', '.jpeg']:
        points = extract_from_png(file_path, sampling_rate, reverse, simplify_epsilon)
    else:
        raise ValueError(f"Format non supporté: {ext}")
    

    if not points:
        raise ValueError("Aucun point extrait")
    
    print(f"\n✅ {len(points)} points extraits (optimisé)")
    print(f"  Premier: x={points[0]['x']}, y={points[0]['y']}")
    print(f"  Dernier: x={points[-1]['x']}, y={points[-1]['y']}")
    
    # Auto-close polygon if requested and available
    if auto_close and CONNECTIVITY_ANALYZER_AVAILABLE:
        original_count = len(points)
        points = close_polygon(points)
        if len(points) > original_count:
            print(f"\n  ✨ Polygone fermé automatiquement: {len(points) - original_count} point(s) ajouté(s)")
    
    # Analyze and display connectivity information using the analyzer module
    if CONNECTIVITY_ANALYZER_AVAILABLE:
        analysis = analyze_polygon_connectivity(points)
        if not analysis['is_connected']:
            print(f"\n  🔗 Type de forme: ISOLÉE (segments déconnectés)")
            print(f"     - Nombre de segments: {analysis['segment_count']}")
            print(f"     - Marqueurs pen_up: {analysis['pen_up_count']}")
            print(f"     💡 Cette forme contient plusieurs tracés séparés")
        else:
            print(f"\n  🔗 Type de forme: CONNECTÉE (forme continue)")
            if analysis['is_closed']:
                print(f"     🔒 Polygone fermé: Le point de départ et le point d'arrivée se rejoignent")
                print(f"     💡 Forme une boucle complète - peut être remplie")
            else:
                print(f"     🔓 Polygone ouvert: Le point de départ et le point d'arrivée ne se rejoignent pas")
                print(f"     💡 Forme un chemin ouvert - considérez la fermeture pour les opérations de remplissage")
    else:
        # Fallback to simple detection if analyzer not available
        pen_up_count = sum(1 for p in points if isinstance(p, dict) and p.get('pen_up', False))
        if pen_up_count > 0:
            segment_count = pen_up_count + 1
            print(f"\n  🔗 Type de forme: ISOLÉE (segments déconnectés)")
            print(f"     - Nombre de segments: {segment_count}")
            print(f"     - Marqueurs pen_up: {pen_up_count}")
            print(f"     💡 Cette forme contient plusieurs tracés séparés")
        else:
            print(f"\n  🔗 Type de forme: CONNECTÉE (forme continue)")
            # Simple check for closed polygon
            if len(points) >= 3:
                first = points[0]
                last = points[-1]
                distance = ((last['x'] - first['x']) ** 2 + (last['y'] - first['y']) ** 2) ** 0.5
                if distance <= 0.01:
                    print(f"     🔒 Polygone fermé: Le point de départ et le point d'arrivée se rejoignent")
                else:
                    print(f"     🔓 Polygone ouvert: Le point de départ et le point d'arrivée ne se rejoignent pas")
            print(f"     💡 Cette forme peut être remplie ou fermée")
  
    return points


def save_path_config(points, colors=None, num_points=None, reversed_path=False, viewbox_info=None):
    """Sauvegarde avec nom aléatoire."""
    output_file = f"path_{uuid.uuid4().hex[:12]}.json"
    
    float_points = []
    for p in points:
        fp = {"x": float(p["x"]), "y": float(p["y"])}
        if "pen_up" in p:
            fp["pen_up"] = p["pen_up"]
        if "path_id" in p:
            fp["path_id"] = p["path_id"]
        float_points.append(fp)

    output = {
        "_comment": "Path config optimisé avec simplification RDP",
        "path_config": float_points
    }

    shape_config = {
        "type": "shape",
        "shape_config": {
            "shape": "polygon",
            "points": [[p["x"], p["y"]] for p in float_points],
            "color": colors.get('stroke', '#000000') if colors else '#000000',
            "stroke_width": 2
        },
        "mode": "draw",
        "skip_rate": 5
    }

    if colors and colors.get('fill'):
        shape_config["shape_config"]["fill_color"] = colors['fill']

    output["suggested_shape_config"] = shape_config
    
    # Analyze connectivity using the analyzer module
    if CONNECTIVITY_ANALYZER_AVAILABLE:
        analysis = analyze_polygon_connectivity(float_points)
        connectivity_metadata = {
            "is_connected": analysis['is_connected'],
            "is_closed": analysis['is_closed'],
            "type": analysis['type'],
            "segment_count": analysis['segment_count'],
            "pen_up_count": analysis['pen_up_count'],
            "description": analysis['description']
        }
    else:
        # Fallback to simple analysis if analyzer not available
        pen_up_count = sum(1 for p in float_points if p.get('pen_up', False))
        is_connected = pen_up_count == 0
        segment_count = pen_up_count + 1
        
        # Simple closed check
        closed = False
        if is_connected and len(float_points) >= 3:
            first = float_points[0]
            last = float_points[-1]
            distance = ((last['x'] - first['x']) ** 2 + (last['y'] - first['y']) ** 2) ** 0.5
            closed = distance <= 0.01
        
        connectivity_metadata = {
            "is_connected": is_connected,
            "is_closed": closed,
            "type": "connected" if is_connected else "isolated",
            "segment_count": segment_count,
            "pen_up_count": pen_up_count,
            "description": "Single continuous path (closed shape, can be filled)" if is_connected 
                          else f"{segment_count} disconnected segments (pen lifts detected)"
        }
    
    output["metadata"] = {
        "num_points": num_points or len(float_points),
        "reversed": reversed_path,
        "extracted_colors": colors,
        "connectivity": connectivity_metadata
    }
    
    # Ajouter le viewBox si disponible
    if viewbox_info:
        output["metadata"]["original_viewbox"] = viewbox_info

    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n💾 Sauvegardé: {output_file}")
    return output_file


# EXEMPLE D'UTILISATION
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python path_extractor.py <file> [options]")
        print("\nExemples:")
        print("  python path_extractor.py arrow.svg")
        print("  python path_extractor.py arrow.svg --sampling 15 --simplify 3.0")
        print("  python path_extractor.py arrow.png --reverse")
        print("\nOptions:")
        print("  --sampling N: Distance entre points (défaut: 10, recommandé: 10-20)")
        print("  --simplify N: Facteur de simplification (défaut: 2.0, recommandé: 2-5)")
        print("  --reverse: Inverser l'ordre des points")
        print("  --no-stroke: Désactiver la surcouche de bordure 1px (SVG uniquement)")
        print("  --auto-close: Fermer automatiquement les polygones ouverts")
        print("\nConseils:")
        print("  - Plus le sampling est élevé, moins il y a de points")
        print("  - Plus le simplify est élevé, plus la forme est simplifiée")
        print("  - Pour un tracé très fluide: --sampling 20 --simplify 5.0")
        print("  - Utilisez --auto-close pour fermer les polygones (point de départ rejoint le point d'arrivée)")
        sys.exit(1)
    
    file_path = sys.argv[1]
    sampling_rate = 10
    simplify_epsilon = 3.0
    reverse = False
    apply_stroke = True
    auto_close = False
    
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--reverse':
            reverse = True
        elif arg == '--no-stroke':
            apply_stroke = False
        elif arg == '--auto-close':
            auto_close = True
        elif arg == '--sampling' and i + 1 < len(sys.argv):
            sampling_rate = int(sys.argv[i + 1])
            i += 1
        elif arg == '--simplify' and i + 1 < len(sys.argv):
            simplify_epsilon = float(sys.argv[i + 1])
            i += 1
        i += 1
    
    try:
        points = extract_path_points(file_path, sampling_rate, reverse, simplify_epsilon, apply_stroke, auto_close)
        
        colors = None
        viewbox_info = None
        if Path(file_path).suffix.lower() == '.svg':
            colors = extract_svg_colors(file_path)
            if colors:
                print(f"\n🎨 Couleurs extraites:")
                if colors.get('fill'):
                    print(f"  Remplissage: {colors['fill']}")
                if colors.get('stroke'):
                    print(f"  Contour: {colors['stroke']}")
            
            viewbox_info = extract_svg_viewbox(file_path)
            if viewbox_info and viewbox_info.get('viewBox'):
                vb = viewbox_info['viewBox']
                print(f"\n📐 ViewBox original: {vb[0]}, {vb[1]}, {vb[2]}, {vb[3]}")
        
        output_file = save_path_config(points, colors, len(points), reverse, viewbox_info)
        
        print(f"\n📋 Aperçu des 10 premiers points:")
        for i, p in enumerate(points[:10]):
            print(f"  {i+1}. x={p['x']}, y={p['y']}")
        if len(points) > 10:
            print(f"  ... et {len(points) - 10} autres points")
        
        print(f"\n✨ Fichier généré avec nom aléatoire!")
        print(f"   Utilise '{output_file}' dans ta config")

    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)