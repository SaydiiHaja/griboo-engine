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
import tempfile
import requests

# Add parent directory to path to import polygon_connectivity
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

CONNECTIVITY_ANALYZER_AVAILABLE = True
try:
    from polygon_connectivity import analyze_polygon_connectivity, is_polygon_closed, close_polygon
except ImportError:
    def analyze_polygon_connectivity(points):
        pen_up_count = sum(1 for p in points if isinstance(p, dict) and p.get('pen_up', False))
        is_connected = pen_up_count == 0
        segment_count = pen_up_count + 1
        closed = False
        if is_connected and len(points) >= 3:
            first = points[0]
            last = points[-1]
            distance = ((last['x'] - first['x']) ** 2 + (last['y'] - first['y']) ** 2) ** 0.5
            closed = distance <= 0.01
        return {
            'is_connected': is_connected,
            'is_closed': closed,
            'type': 'connected' if is_connected else 'isolated',
            'segment_count': segment_count,
            'pen_up_count': pen_up_count,
            'description': 'Single continuous path (closed shape, can be filled)' if is_connected 
                          else f'{segment_count} disconnected segments (pen lifts detected)'
        }
    def is_polygon_closed(points, threshold=0.01):
        if len(points) < 3:
            return False
        first = points[0]
        last = points[-1]
        distance = ((last['x'] - first['x']) ** 2 + (last['y'] - first['y']) ** 2) ** 0.5
        return distance <= threshold
    def close_polygon(points, threshold=0.01):
        if not points or len(points) < 2:
            return points
        if is_polygon_closed(points, threshold):
            return points
        return points + [points[0].copy()]

SUBPATH_DISTANCE_THRESHOLD = 0.01


def download_url_to_temp(url):
    """
    Télécharge une URL vers un fichier temporaire.
    
    Args:
        url: L'URL à télécharger
        
    Returns:
        str: Chemin vers le fichier temporaire téléchargé
        
    Raises:
        Exception: Si le téléchargement échoue
    """
    try:
        print(f"  📥 Téléchargement depuis URL...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Extraire l'extension depuis l'URL (ignorer les query params)
        parsed_url = urlparse(url)
        path_component = unquote(parsed_url.path)
        ext = Path(path_component).suffix
        
        # Créer un fichier temporaire avec la bonne extension
        temp_file = tempfile.NamedTemporaryFile(mode='wb', suffix=ext, delete=False)
        temp_file.write(response.content)
        temp_file.close()
        
        print(f"  ✅ Téléchargé vers: {temp_file.name}")
        return temp_file.name
    except requests.RequestException as e:
        raise Exception(f"Échec du téléchargement de l'URL: {e}")


def is_url(path):
    """Vérifie si un chemin est une URL."""
    return isinstance(path, str) and (path.startswith('http://') or path.startswith('https://'))


def handle_file_or_url(file_path):
    """
    Gère à la fois les fichiers locaux et les URLs.
    
    Args:
        file_path: Chemin vers un fichier local ou une URL
        
    Returns:
        tuple: (chemin_fichier_local, est_temporaire)
    """
    if is_url(file_path):
        temp_path = download_url_to_temp(file_path)
        return temp_path, True
    return file_path, False


def has_closepath_command(path_data):
    """
    Détecte si un chemin SVG contient une commande Z ou z (closepath).
    
    Args:
        path_data: La chaîne 'd' d'un élément path SVG
        
    Returns:
        bool: True si le chemin contient une commande Z/z
    """
    if not path_data:
        return False
    
    # Rechercher Z ou z qui n'est pas dans un nombre (comme "1.2e-5")
    # On vérifie qu'il y a un espace, une virgule ou une fin de chaîne après
    pattern = r'[Zz](?=[\s,]|$)'
    return bool(re.search(pattern, path_data))


def detect_path_closure_info(path_data, points):
    """
    Analyse complète de la fermeture d'un chemin SVG.
    
    Args:
        path_data: La chaîne 'd' du path SVG
        points: Les points extraits du chemin
        
    Returns:
        dict: Informations détaillées sur la fermeture
    """
    has_z_command = has_closepath_command(path_data)
    
    # Vérifier la distance géométrique
    geometrically_closed = False
    distance = float('inf')
    
    if len(points) >= 3:
        first = points[0]
        last = points[-1]
        distance = ((last['x'] - first['x']) ** 2 + (last['y'] - first['y']) ** 2) ** 0.5
        geometrically_closed = distance <= 0.01
    
    return {
        'has_z_command': has_z_command,
        'geometrically_closed': geometrically_closed,
        'endpoint_distance': distance,
        'is_truly_closed': has_z_command or geometrically_closed,
        'closure_method': 'Z command' if has_z_command else ('geometric' if geometrically_closed else 'open')
    }


def apply_stroke_overlay(root, stroke_width="1px"):
    """Apply a stroke overlay to all path elements in the SVG."""
    paths_modified = 0
    
    for elem in root.iter():
        if elem.tag.endswith('path'):
            existing_stroke = elem.get('stroke')
            style = elem.get('style', '')
            
            has_stroke_in_style = False
            if style:
                for prop in style.split(';'):
                    if ':' in prop:
                        key, value = prop.split(':', 1)
                        if key.strip() == 'stroke' and value.strip() not in ['none', '']:
                            has_stroke_in_style = True
                            break
            
            if not existing_stroke or existing_stroke == 'none':
                if not has_stroke_in_style:
                    elem.set('stroke', '#000000')
                    elem.set('stroke-width', stroke_width)
                    paths_modified += 1
            else:
                existing_width = elem.get('stroke-width', '0')
                try:
                    width_value = float(existing_width.replace('px', '').replace('pt', ''))
                    if width_value < 1:
                        elem.set('stroke-width', stroke_width)
                        paths_modified += 1
                except (ValueError, AttributeError):
                    elem.set('stroke-width', stroke_width)
                    paths_modified += 1
    
    return paths_modified


def parse_transform(transform_str):
    """Parse SVG transform attribute and return a transformation matrix."""
    if not transform_str:
        return np.eye(3)
    
    matrix = np.eye(3)
    
    matrix_match = re.search(r'matrix\s*\(\s*([^)]+)\s*\)', transform_str)
    if matrix_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', matrix_match.group(1).strip()) if v.strip()]
        if len(values) == 6:
            a, b, c, d, e, f = values
            matrix = np.array([[a, c, e], [b, d, f], [0, 0, 1]])
            return matrix
    
    translate_match = re.search(r'translate\s*\(\s*([^)]+)\s*\)', transform_str)
    if translate_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', translate_match.group(1).strip()) if v.strip()]
        tx = values[0]
        ty = values[1] if len(values) > 1 else 0
        translate_matrix = np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]])
        matrix = translate_matrix @ matrix
    
    scale_match = re.search(r'scale\s*\(\s*([^)]+)\s*\)', transform_str)
    if scale_match:
        values = [float(v.strip()) for v in re.split(r'[,\s]+', scale_match.group(1).strip()) if v.strip()]
        sx = values[0]
        sy = values[1] if len(values) > 1 else sx
        scale_matrix = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])
        matrix = scale_matrix @ matrix
    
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
    """Simplifie les points avec l'algorithme Ramer-Douglas-Peucker."""
    if len(points) < 3:
        return points
    
    subpaths = []
    current_subpath = []
    
    for i, p in enumerate(points):
        if i > 0 and points[i-1].get('pen_up', False):
            if current_subpath:
                subpaths.append(current_subpath)
            current_subpath = [p]
        else:
            current_subpath.append(p)
    
    if current_subpath:
        subpaths.append(current_subpath)
    
    result = []
    total_before = len(points)
    
    for subpath_idx, subpath in enumerate(subpaths):
        if len(subpath) < 3:
            # Même pour les subpaths courts, on doit gérer les marqueurs correctement
            for i, p in enumerate(subpath):
                point = p.copy()
                # Si c'est le dernier point d'un subpath court et pas le dernier subpath,
                # et qu'il a is_closed_segment ou pen_up, on doit préserver ces marqueurs
                if i == len(subpath) - 1 and subpath_idx < len(subpaths) - 1:
                    if point.get('is_closed_segment'):
                        point["pen_up"] = True
                        point["is_closed"] = True
                    elif point.get('pen_up'):
                        # Préserver pen_up existant
                        if 'is_closed' not in point:
                            point["is_closed"] = False
                result.append(point)
            continue
        
        # Vérifier si le premier point a pen_up (à préserver)
        first_point = subpath[0]
        has_pen_up_start = first_point.get('pen_up', False)
        
        # Vérifier si le dernier point est un point de retour (à préserver)
        last_point = subpath[-1]
        is_return_point = last_point.get('is_closed_segment', False)
        
        # Déterminer les points à simplifier
        # Exclure le premier point si pen_up, et le dernier si point de retour
        if has_pen_up_start and is_return_point:
            points_to_simplify = subpath[1:-1]
        elif has_pen_up_start:
            points_to_simplify = subpath[1:]
        elif is_return_point:
            points_to_simplify = subpath[:-1]
        else:
            points_to_simplify = subpath
        
        if len(points_to_simplify) < 3:
            result.extend(subpath)
            continue
        
        path_id = subpath[0].get("path_id")
        pts = np.array(
            [[p["x"], p["y"]] for p in points_to_simplify],
            dtype=np.float32
        )
        simplified = cv2.approxPolyDP(pts, epsilon, closed=False)
        
        # Ajouter le premier point s'il avait pen_up
        if has_pen_up_start:
            result.append(first_point)
        
        # Ajouter les points simplifiés
        for idx, pt in enumerate(simplified):
            p = {"x": float(pt[0][0]), "y": float(pt[0][1])}
            if path_id is not None:
                p["path_id"] = path_id
            
            # Si c'est le dernier point simplifié ET il n'y a PAS de point de retour à ajouter après
            # ET ce n'est pas le dernier subpath, on doit transférer les marqueurs du dernier point original
            if idx == len(simplified) - 1 and not is_return_point and subpath_idx < len(subpaths) - 1:
                last_original = subpath[-1]
                if last_original.get('pen_up'):
                    p["pen_up"] = True
                if 'is_closed' in last_original:
                    p["is_closed"] = last_original["is_closed"]
            
            result.append(p)
        
        # Ajouter le point de retour s'il existe, avec les marqueurs appropriés
        if is_return_point:
            return_point = last_point.copy()
            # Ajouter pen_up et is_closed pour tous les points de retour (y compris le dernier subpath)
            return_point["pen_up"] = True
            return_point["is_closed"] = True
            result.append(return_point)
    
    print(f"  📉 Simplification RDP: {total_before} → {len(result)} points ({len(subpaths)} sous-chemins, epsilon={epsilon})")
    return result


def extract_svg_colors(svg_path):
    """Extrait les couleurs de remplissage et de contour d'un SVG."""
    local_path, is_temp = handle_file_or_url(svg_path)
    try:
        tree = ET.parse(local_path)
        root = tree.getroot()
        
        colors = {'fill': None, 'stroke': None, 'has_fill_rule': False}
        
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
            
            # Only set defaults if absolutely no color information is found
            # This preserves user-specified colors and avoids forcing black
            # when the SVG should be stroked/filled with a different color
            if not colors['stroke'] and not colors['fill'] and not colors['has_fill_rule']:
                # No color information at all, default to black stroke
                colors['stroke'] = '#000000'
        
        return colors if (colors['fill'] or colors['stroke']) else None
    finally:
        if is_temp and os.path.exists(local_path):
            os.unlink(local_path)


def extract_svg_viewbox(svg_path):
    """Extrait le viewBox et les dimensions du SVG original."""
    local_path, is_temp = handle_file_or_url(svg_path)
    try:
        tree = ET.parse(local_path)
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
    finally:
        if is_temp and os.path.exists(local_path):
            os.unlink(local_path)


def extract_from_svg(svg_path, sampling_rate=1, reverse=False, simplify_epsilon=2.0, apply_stroke=True):
    """Extrait les points d'un SVG avec détection de la commande Z et gestion améliorée.
    
    Args:
        sampling_rate: Distance en pixels entre les points échantillonnés (défaut: 1).
                      Valeur plus petite = plus de points = meilleure fidélité à l'original.
    """
    local_path, is_temp = handle_file_or_url(svg_path)
    try:
        from svgpathtools import svg2paths, parse_path, Path as SVGPath
        tree = ET.parse(local_path)
        root = tree.getroot()
    except ImportError:
        if is_temp and os.path.exists(local_path):
            os.unlink(local_path)
        print("⚠️  svgpathtools non disponible")
        return []
    except FileNotFoundError:
        if is_temp and os.path.exists(local_path):
            os.unlink(local_path)
        print(f"❌ Fichier SVG introuvable: {svg_path}")
        return []
    
    if apply_stroke:
        paths_modified = apply_stroke_overlay(root, stroke_width="1px")
        if paths_modified > 0:
            print(f"  ✨ Appliqué surcouche de bordure 1px sur {paths_modified} path(s)")
    
    paths_and_elements = []
    for elem in root.iter():
        if elem.tag.endswith('path'):
            path_data = elem.get('d')
            if path_data:
                paths_and_elements.append((parse_path(path_data), elem, path_data))
    
    if not paths_and_elements:
        print("⚠️  Aucun chemin trouvé")
        return []
    
    print(f"  Trouvé {len(paths_and_elements)} path(s) SVG")
    
    all_points = []
    all_closure_info = []
    
    for path_index, (path, path_elem, path_data) in enumerate(paths_and_elements):
        path_length = path.length()
        if path_length == 0:
            continue
        
        continuous_groups = []
        current_group = []
        
        for seg_idx, segment in enumerate(path):
            if seg_idx == 0:
                current_group.append(segment)
            else:
                prev_end = path[seg_idx - 1].end
                curr_start = segment.start
                dist = abs(curr_start - prev_end)
                if dist < SUBPATH_DISTANCE_THRESHOLD:
                    current_group.append(segment)
                else:
                    if current_group:
                        continuous_groups.append(current_group)
                    current_group = [segment]
        
        if current_group:
            continuous_groups.append(current_group)
        
        print(f"  Extraction du path {path_index+1}... ({len(continuous_groups)} sous-chemins continus)")
        
        for group_idx, group in enumerate(continuous_groups):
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
                    "path_id": path_index
                }
                path_points.append(point)
            
            transform_matrix = get_element_transform_chain(path_elem, root)
            if not np.allclose(transform_matrix, np.eye(3)):
                path_points = apply_transform_to_points(path_points, transform_matrix)
            
            # Analyser la fermeture AVANT d'ajouter les points
            closure_info = detect_path_closure_info(path_data, path_points)
            closure_info['path_index'] = path_index
            closure_info['subpath_index'] = group_idx
            all_closure_info.append(closure_info)
            
            # Afficher les infos de fermeture
            if closure_info['has_z_command']:
                print(f"      🔒 Commande Z détectée - chemin explicitement fermé")
            elif closure_info['geometrically_closed']:
                print(f"      🔒 Fermé géométriquement (distance: {closure_info['endpoint_distance']:.4f})")
            else:
                print(f"      🔓 Chemin ouvert (distance: {closure_info['endpoint_distance']:.4f})")
            
            # Stocker le premier point du segment pour potentiellement le rajouter plus tard
            first_point_of_segment = path_points[0].copy()
            is_closed = closure_info['is_truly_closed']
            geometrically_closed = closure_info['geometrically_closed']
            
            # Déterminer si c'est le dernier segment
            is_last_segment = (path_index == len(paths_and_elements) - 1 and 
                             group_idx == len(continuous_groups) - 1)
            
            if len(all_points) > 0:
                # Ce n'est pas le premier segment
                # On doit marquer la fin du segment précédent avec pen_up et is_closed
                # Chercher si le dernier point du segment précédent est un point de retour
                prev_segment_was_closed = all_points[-1].get('is_closed_segment', False)
                
                # Marquer le dernier point du segment précédent (qu'il soit un point de retour ou non)
                all_points[-1]["pen_up"] = True
                all_points[-1]["is_closed"] = prev_segment_was_closed
                
                # Ajouter tous les points du nouveau segment
                all_points.extend(path_points)
                
                # Si le segment actuel est fermé, ajouter un point de retour SEULEMENT si pas déjà géométriquement fermé
                if is_closed and not geometrically_closed:
                    return_point = first_point_of_segment.copy()
                    return_point["is_closed_segment"] = True  # Marquer temporairement pour le prochain segment
                    all_points.append(return_point)
                    print(f"      ↩️  Point de retour ajouté pour fermer le segment")
                elif is_closed and geometrically_closed:
                    # Le chemin est déjà géométriquement fermé, marquer juste le dernier point comme point de retour
                    all_points[-1]["is_closed_segment"] = True
                    print(f"      🔒 Segment déjà fermé géométriquement (dernier point = premier point)")
            else:
                # Premier segment: juste ajouter les points
                all_points.extend(path_points)
                
                # Si fermé, ajouter le point de retour SEULEMENT si pas déjà géométriquement fermé
                if is_closed and not geometrically_closed:
                    return_point = first_point_of_segment.copy()
                    return_point["is_closed_segment"] = True  # Marquer temporairement pour le prochain segment
                    all_points.append(return_point)
                    print(f"      ↩️  Point de retour ajouté pour fermer le segment")
                elif is_closed and geometrically_closed:
                    # Le chemin est déjà géométriquement fermé, marquer juste le dernier point comme point de retour
                    all_points[-1]["is_closed_segment"] = True
                    print(f"      🔒 Segment déjà fermé géométriquement (dernier point = premier point)")

    # Mark the last point of the final segment with pen_up and is_closed
    # This is needed because the loop only marks previous segments when a new segment starts
    if len(all_points) > 0:
        last_segment_was_closed = all_points[-1].get('is_closed_segment', False)
        all_points[-1]["pen_up"] = True
        all_points[-1]["is_closed"] = last_segment_was_closed
        if last_segment_was_closed:
            print(f"  🔒 Dernier segment marqué comme fermé")

    if simplify_epsilon > 0 and len(all_points) > 20:
        all_points = simplify_points_rdp(all_points, epsilon=simplify_epsilon)
    
    if reverse:
        all_points = all_points[::-1]
    
    # Nettoyer les métadonnées temporaires et préparer les points finaux
    final_points = []
    for p in all_points:
        rp = {"x": round(p["x"], 2), "y": round(p["y"], 2)}
        if "pen_up" in p:
            rp["pen_up"] = p["pen_up"]
        if "path_id" in p:
            rp["path_id"] = p["path_id"]
        if "is_closed" in p:
            rp["is_closed"] = p["is_closed"]
        # Ne pas copier is_closed_segment (c'était temporaire)
        final_points.append(rp)
    
    # Nettoyer le fichier temporaire si nécessaire
    if is_temp and os.path.exists(local_path):
        os.unlink(local_path)
    
    # Retourner les points ET les infos de fermeture
    return final_points, all_closure_info


def extract_from_png(image_path, sampling_rate=1, reverse=False, simplify_epsilon=2.0):
    """Extrait les points d'une image PNG en détectant les contours.
    
    Args:
        sampling_rate: Distance en pixels entre les points échantillonnés (défaut: 1).
                      Valeur plus petite = plus de points = meilleure fidélité à l'original.
    """
    """Extrait les points d'une image PNG/JPG avec simplification."""
    local_path, is_temp = handle_file_or_url(image_path)
    try:
        img = cv2.imread(local_path, cv2.IMREAD_UNCHANGED)
        
        if img is None:
            raise ValueError(f"Impossible de charger: {image_path}")
        
        if len(img.shape) == 3:
            if img.shape[2] == 4:
                gray = 255 - img[:, :, 3]
            else:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img
        
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        binary = cv2.Canny(blurred, 50, 150)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) == 0:
            raise ValueError("Aucun contour trouvé")
        
        largest_contour = max(contours, key=cv2.contourArea)
        
        all_points = []
        for i, point in enumerate(largest_contour):
            if i % sampling_rate == 0:
                x, y = point[0]
                all_points.append({"x": int(x), "y": int(y)})
        
        if simplify_epsilon > 0 and len(all_points) > 20:
            all_points = simplify_points_rdp(all_points, epsilon=simplify_epsilon)
        
        if reverse:
            all_points = all_points[::-1]
        
        return all_points, None
    finally:
        if is_temp and os.path.exists(local_path):
            os.unlink(local_path)


def extract_path_points(file_path, sampling_rate=1, reverse=False, simplify_epsilon=2.0, apply_stroke=True, auto_close=True):
    """Extrait les points d'un fichier SVG ou PNG.
    
    Args:
        sampling_rate: Distance en pixels entre les points échantillonnés (défaut: 1).
                      Valeur plus petite = plus de points = meilleure fidélité à l'original.
    """
    """Extrait les points avec détection de la commande Z et fermeture automatique."""
    if isinstance(file_path, str) and (file_path.startswith('http://') or file_path.startswith('https://')):
        parsed_url = urlparse(file_path)
        path_component = unquote(parsed_url.path)
        ext = Path(path_component).suffix.lower()
    else:
        ext = Path(file_path).suffix.lower()
    
    print(f"📸 Analyse: {file_path}")
    print(f"  Format: {ext}")
    print(f"  Sampling: {sampling_rate}px, Simplification: {simplify_epsilon}")
    
    closure_info = None
    if ext == '.svg':
        points, closure_info = extract_from_svg(file_path, sampling_rate, reverse, simplify_epsilon, apply_stroke)
    elif ext in ['.png', '.jpg', '.jpeg']:
        points, _ = extract_from_png(file_path, sampling_rate, reverse, simplify_epsilon)
    else:
        raise ValueError(f"Format non supporté: {ext}")
    
    if not points:
        raise ValueError("Aucun point extrait")
    
    print(f"\n✅ {len(points)} points extraits (optimisé)")
    print(f"  Premier: x={points[0]['x']}, y={points[0]['y']}")
    print(f"  Dernier: x={points[-1]['x']}, y={points[-1]['y']}")
    
    # Afficher le résumé de fermeture
    if closure_info:
        print(f"\n📊 Résumé de fermeture:")
        for info in closure_info:
            print(f"  Path {info['path_index']+1}, Subpath {info['subpath_index']+1}:")
            print(f"    - Méthode: {info['closure_method']}")
            print(f"    - Vraiment fermé: {'Oui' if info['is_truly_closed'] else 'Non'}")
    
    if auto_close and CONNECTIVITY_ANALYZER_AVAILABLE:
        original_count = len(points)
        points = close_polygon(points)
        if len(points) > original_count:
            print(f"\n  ✨ Polygone fermé automatiquement: {len(points) - original_count} point(s) ajouté(s)")
    
    if CONNECTIVITY_ANALYZER_AVAILABLE:
        analysis = analyze_polygon_connectivity(points)
        if not analysis['is_connected']:
            print(f"\n  🔗 Type de forme: ISOLÉE (segments déconnectés)")
            print(f"     - Nombre de segments: {analysis['segment_count']}")
            print(f"     - Marqueurs pen_up: {analysis['pen_up_count']}")
        else:
            print(f"\n  🔗 Type de forme: CONNECTÉE (forme continue)")
            if analysis['is_closed']:
                print(f"     🔒 Polygone fermé")
            else:
                print(f"     🔓 Polygone ouvert")
    
    return points, closure_info


def save_path_config(points, colors=None, num_points=None, reversed_path=False, viewbox_info=None, closure_info=None):
    """Sauvegarde avec informations de fermeture Z."""
    output_file = f"path_{uuid.uuid4().hex[:12]}.json"
    
    # Déterminer si le chemin est vraiment fermé
    is_truly_closed = False
    
    # D'abord, vérifier les infos de fermeture SVG (détection Z ou géométrique)
    if closure_info:
        is_truly_closed = any(info['is_truly_closed'] for info in closure_info)
    
    # Si pas d'infos SVG, vérifier la fermeture géométrique des points
    if not is_truly_closed and len(points) >= 3:
        first = points[0]
        last = points[-1]
        dx = last['x'] - first['x']
        dy = last['y'] - first['y']
        distance = (dx * dx + dy * dy) ** 0.5
        is_truly_closed = distance <= 0.01
    
    float_points = []
    for p in points:
        fp = {"x": float(p["x"]), "y": float(p["y"])}
        if "pen_up" in p:
            fp["pen_up"] = p["pen_up"]
        if "path_id" in p:
            fp["path_id"] = p["path_id"]
        if "is_closed" in p:
            fp["is_closed"] = p["is_closed"]
        float_points.append(fp)

    output = {
        "_comment": "Path config optimisé avec détection Z et simplification RDP",
        "is_closed": is_truly_closed,
        "path_config": float_points
    }


    # Nettoyer la liste des points
    cleaned_points = []
    for i, point in enumerate(float_points):
        # Si c'est le dernier point
        is_last = (i == len(float_points) - 1)
        first_point = float_points[0]
        is_same_as_first = (abs(point["x"] - first_point["x"]) < 0.01 and abs(point["y"] - first_point["y"]) < 0.01)
        # Si le chemin est fermé, on veut garder le dernier point et le marquer is_closed
        if is_last:
            if is_truly_closed:
                new_point = point.copy()
                new_point["pen_up"] = True
                new_point["is_closed"] = True
                cleaned_points.append(new_point)
            else:
                # Si le dernier point est le même que le premier et non fermé, on ne l'ajoute pas
                if is_same_as_first and not point.get("is_closed", False):
                    if cleaned_points:
                        cleaned_points[-1]["pen_up"] = True
                    continue
                new_point = point.copy()
                new_point["pen_up"] = True
                cleaned_points.append(new_point)
        else:
            cleaned_points.append(point.copy())


    # Forcer is_closed: True sur le dernier point
    if cleaned_points:
        cleaned_points[-1]["is_closed"] = True
    output["path_config"] = cleaned_points

    # Convertir les points nettoyés en tableau pour suggested_shape_config
    points_array = [[p["x"], p["y"]] for p in cleaned_points]

    shape_config = {
        "type": "shape",
        "shape_config": {
            "shape": "polygon",
            "points": points_array,
            "color": colors.get('stroke', '#000000') if colors else '#000000',
            "stroke_width": 2
        },
        "mode": "draw",
        "skip_rate": 5
    }

    if colors and colors.get('fill'):
        shape_config["shape_config"]["fill_color"] = colors['fill']

    output["suggested_shape_config"] = shape_config
    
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
        pen_up_count = sum(1 for p in float_points if p.get('pen_up', False))
        is_connected = pen_up_count == 0
        segment_count = pen_up_count + 1
        closed = False
        if is_connected and len(float_points) >= 3:
            first = float_points[0]
            last = float_points[-1]
            dx = last['x'] - first['x']
            dy = last['y'] - first['y']
            distance = (dx * dx + dy * dy) ** 0.5
            closed = distance <= 0.01
        connectivity_metadata = {
            "is_connected": is_connected,
            "is_closed": closed,
            "type": "connected" if is_connected else "isolated",
            "segment_count": segment_count,
            "pen_up_count": pen_up_count,
            "description": ("Single continuous path" if is_connected
                           else f"{segment_count} disconnected segments")
        }
    
    # Ajouter les infos de fermeture Z
    if closure_info:
        connectivity_metadata['svg_closure_info'] = closure_info
    
    output["metadata"] = {
        "num_points": num_points or len(float_points),
        "reversed": reversed_path,
        "extracted_colors": colors,
        "connectivity": connectivity_metadata
    }
    
    if viewbox_info:
        output["metadata"]["original_viewbox"] = viewbox_info

    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n💾 Sauvegardé: {output_file}")
    return output_file


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python path_extractor.py <file> [options]")
        print("\nExemples:")
        print("  python path_extractor.py arrow.svg")
        print("  python path_extractor.py arrow.svg --sampling 15 --simplify 3.0")
        print("\nOptions:")
        print("  --sampling N: Distance entre points (défaut: 1, plus petit = plus fidèle)")
        print("  --simplify N: Facteur de simplification (défaut: 2.0)")
        print("  --reverse: Inverser l'ordre des points")
        print("  --no-stroke: Désactiver la surcouche de bordure 1px")
        print("  --auto-close: Fermer automatiquement les polygones ouverts")
        print("\nNouveau: Détection automatique de la commande Z (closepath)")
        print("         Ajout automatique de points de retour pour segments fermés")
        sys.exit(1)
    
    file_path = sys.argv[1]
    sampling_rate = 1  # Réduit à 1 pour fidélité maximale (1 point par pixel)
    simplify_epsilon = 3.0
    reverse = False
    apply_stroke = True
    auto_close = True
    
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
        points, closure_info = extract_path_points(
            file_path, sampling_rate, reverse, simplify_epsilon,
            apply_stroke, auto_close
        )
        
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
        
        output_file = save_path_config(
            points, colors, len(points), reverse, viewbox_info,
            closure_info
        )
        
        print(f"\n📋 Aperçu des 10 premiers points:")
        for i, p in enumerate(points[:10]):
            marker = " [pen_up]" if p.get('pen_up', False) else ""
            closed_marker = f" [closed={p['is_closed']}]" if 'is_closed' in p else ""
            print(f"  {i+1}. x={p['x']}, y={p['y']}{marker}{closed_marker}")
        if len(points) > 10:
            print(f"  ... et {len(points) - 10} autres points")
        
        print(f"\n✨ Fichier généré avec nom aléatoire!")
        print(f"   Utilise '{output_file}' dans ta config")

    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)