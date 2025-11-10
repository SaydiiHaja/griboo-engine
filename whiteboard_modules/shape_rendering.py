"""
Shape Rendering Module - Enhanced Version

Shape rendering functions for whiteboard animator with perfect SVG rendering.

This module contains functions for:
- Shape configuration scaling
- Rendering geometric shapes (circles, rectangles, triangles, polygons, lines, arrows)
- Progressive arrow drawing
- Advanced SVG path rendering with Bezier curves

ARCHITECTURE NOTE - Path Config vs Shape Config:
================================================
For polygon shapes, there's an important architectural distinction:
- layer['path_config']: Contains the actual path points (coordinates)
- shape_config: Contains only metadata (color, stroke_width, etc.)

When calling render_shape_to_image(), the caller must:
1. Copy shape_config
2. Add 'points' from layer['path_config'] to create a render_config
3. Pass the render_config to this function

Example from whiteboard_animator.py:
    render_config = shape_config.copy()
    if shape_type == 'polygon' and 'path_config' in layer:
        render_config['points'] = layer['path_config']
    layer_img = render_shape_to_image(render_config, width, height)

This separation ensures:
- Points are stored once in layer['path_config'] for path_follow animations
- Shape metadata is kept separate for rendering configuration
- No duplication of point data
"""

import cv2
import numpy as np
import math

# Constants for pen_up marker rendering
PEN_UP_MARKER_SIZE_RATIO = 1.5  # Ratio of marker size to stroke width

from scipy.ndimage import gaussian_filter1d 
from scipy.interpolate import make_interp_spline
def scale_shape_config(shape_config, scale_x, scale_y):
    """Scale shape configuration properties for resolution adaptation.
    
    Args:
        shape_config: Shape configuration dictionary to scale
        scale_x: Horizontal scale factor
        scale_y: Vertical scale factor
        
    Returns:
        Scaled copy of shape_config
    """
    # Create a copy to avoid modifying the original
    scaled_config = shape_config.copy()
    
    # Scale polygon points
    if scaled_config.get('shape') == 'polygon' and 'points' in scaled_config:
        points = scaled_config['points']
        
        # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]
        if points:
            if isinstance(points[0], dict) and 'x' in points[0] and 'y' in points[0]:
                scaled_config['points'] = [{**p, 'x': p['x'] * scale_x, 'y': p['y'] * scale_y} for p in points]
            elif isinstance(points[0], (list, tuple)) and len(points[0]) >= 2:
                scaled_config['points'] = [[p[0] * scale_x, p[1] * scale_y] for p in points]
            else:
                print(f"    ⚠️ Warning: Cannot scale polygon points - unexpected format")
    
    # Scale position if present in shape_config
    if 'position' in scaled_config:
        pos = scaled_config['position']
        scaled_config['position'] = {
            'x': pos.get('x', 0) * scale_x,
            'y': pos.get('y', 0) * scale_y
        }
    
    # Scale size/dimensions
    if 'size' in scaled_config:
        scaled_config['size'] = scaled_config['size'] * min(scale_x, scale_y)
    if 'width' in scaled_config:
        scaled_config['width'] = scaled_config['width'] * scale_x
    if 'height' in scaled_config:
        scaled_config['height'] = scaled_config['height'] * scale_y
    
    # Scale line/arrow coordinates
    if 'start' in scaled_config:
        start = scaled_config['start']
        if isinstance(start, (list, tuple)) and len(start) == 2:
            scaled_config['start'] = [start[0] * scale_x, start[1] * scale_y]
    if 'end' in scaled_config:
        end = scaled_config['end']
        if isinstance(end, (list, tuple)) and len(end) == 2:
            scaled_config['end'] = [end[0] * scale_x, end[1] * scale_y]
    
    # Scale arrow head size
    if 'arrow_size' in scaled_config:
        scaled_config['arrow_size'] = scaled_config['arrow_size'] * min(scale_x, scale_y)
    
    return scaled_config


def render_shape_to_image(shape_config, target_width, target_height):
    """Render geometric shapes to an image using OpenCV with perfect quality.
    
    Args:
        shape_config: Dictionary with shape configuration:
            - shape: Shape type ("circle", "rectangle", "triangle", "polygon", "line", "arrow")
            - color: Shape color as RGB tuple or hex string (default: (0, 0, 0) black)
            - fill_color: Fill color as RGB tuple or hex string (default: None - no fill)
            - stroke_width: Line thickness in pixels (default: 2)
            - position: Dict with x, y for shape center/start (default: canvas center)
            - size: Size parameter (radius for circle, width/height for rectangle, etc.)
            - width: Width for rectangle (alternative to size)
            - height: Height for rectangle (alternative to size)
            - points: List of points for polygon [[x1, y1], [x2, y2], ...]
                     NOTE: For polygon shapes, points should come from layer['path_config'],
                     not from the original shape_config. The caller must add them to a 
                     render_config before calling this function. See module docstring.
            - start: Start point for line/arrow [x, y]
            - end: End point for line/arrow [x, y]
            - arrow_size: Arrow head size for arrow type (default: 20)
            - line_join: Line join style ("miter", "round", "bevel") for polygons (default: "round")
            - line_cap: Line cap style ("butt", "round", "square") for lines (default: "round")
            - smooth_polygon: Enable Gaussian smoothing for polygon curves (default: True)
        target_width: Canvas width
        target_height: Canvas height
        
    Returns:
        numpy array (BGR format) with rendered shape on white background
    """
    # Create a white canvas with higher resolution for anti-aliasing
    scale_factor = 4  # 4x supersampling for perfect quality
    img = np.ones((target_height * scale_factor, target_width * scale_factor, 3), dtype=np.uint8) * 255
    
    # Helper function to convert hex color to BGR
    def parse_color(color_value):
        if isinstance(color_value, str) and color_value.startswith('#'):
            # Convert hex to RGB then to BGR
            hex_color = color_value.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return (rgb[2], rgb[1], rgb[0])  # BGR for OpenCV
        elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:
            # Assume RGB, convert to BGR
            return (color_value[2], color_value[1], color_value[0])
        return color_value
    
    # Extract configuration
    shape_type = shape_config.get('shape', 'circle')
    color = parse_color(shape_config.get('color', (0, 0, 0)))
    fill_color = shape_config.get('fill_color', None)
    if fill_color:
        fill_color = parse_color(fill_color)
    stroke_width = int(shape_config.get('stroke_width', 2) * scale_factor)
    position = shape_config.get('position', {'x': target_width // 2, 'y': target_height // 2})
    size = shape_config.get('size', 100)
    
    # Line join and cap styles
    line_join_style = shape_config.get('line_join', 'round')
    line_cap_style = shape_config.get('line_cap', 'round')
    
    # Convert line join to OpenCV constant
    line_join_map = {
        'miter': cv2.LINE_AA,
        'round': cv2.LINE_AA,
        'bevel': cv2.LINE_AA
    }
    line_join = line_join_map.get(line_join_style, cv2.LINE_AA)
    
    # Extract position
    x = int(position.get('x', target_width // 2) * scale_factor)
    y = int(position.get('y', target_height // 2) * scale_factor)
    
    # Draw based on shape type with enhanced anti-aliasing
    if shape_type == 'circle':
        radius = int(size * scale_factor)
        if fill_color:
            cv2.circle(img, (x, y), radius, fill_color, -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), radius, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'rectangle':
        width = shape_config.get('width', size)
        height = shape_config.get('height', size)
        x1 = int((x / scale_factor - width / 2) * scale_factor)
        y1 = int((y / scale_factor - height / 2) * scale_factor)
        x2 = int((x / scale_factor + width / 2) * scale_factor)
        y2 = int((y / scale_factor + height / 2) * scale_factor)
        if fill_color:
            cv2.rectangle(img, (x1, y1), (x2, y2), fill_color, -1, cv2.LINE_AA)
        cv2.rectangle(img, (x1, y1), (x2, y2), color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'triangle':
        # Equilateral triangle
        SQRT_3_OVER_2 = 0.866025403784
        h = int(size * scale_factor * SQRT_3_OVER_2)
        pts = np.array([
            [x, y - int(2*h/3)],
            [x - int(size * scale_factor / 2), y + int(h/3)],
            [x + int(size * scale_factor / 2), y + int(h/3)]
        ], np.int32)
        pts = pts.reshape((-1, 1, 2))
        if fill_color:
            cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
        cv2.polylines(img, [pts], True, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'polygon':
        points = shape_config.get('points', [])
        if points:
            # Scale all points
            def scale_point(p):
                if isinstance(p, dict):
                    return [int(p['x'] * scale_factor), int(p['y'] * scale_factor)]
                else:
                    return [int(p[0] * scale_factor), int(p[1] * scale_factor)]
            
            # Enhanced polygon drawing with smooth curves
            # Enhanced polygon drawing with smooth curves
            def draw_smooth_polygon(pts_list, close_path):
                if len(pts_list) < 2:
                    return
                
                # Convert to numpy array
                pts_array = np.array(pts_list, dtype=np.float32)
                
                # --- LOGIQUE D'INTERPOLATION PARAMÉTRIQUE (R3) ---
                smoothing_enabled = shape_config.get('smooth_polygon', True)
                if smoothing_enabled and len(pts_array) >= 3:
                    try:
                        # 1. Préparer les données
                        # Chaque ligne de pts_array est un point [x, y]
                        
                        # 2. Créer un paramètre de temps 't' pour l'interpolation
                        t = np.arange(len(pts_array))
                        
                        # 3. Définir les conditions aux limites (Boundary Condition)
                        bc = 'not-a-knot' # Par défaut pour les chemins ouverts
                        
                        if close_path:
                            # 'periodic' est la clé pour une fermeture super lisse
                            bc = 'periodic'
                            
                            # Pour une spline périodique, nous ajoutons le premier point
                            # à la fin SEULEMENT si bc_type='periodic' n'est pas utilisé directement
                            # Cependant, make_interp_spline gère cela pour nous en interne,
                            # donc nous allons simplement passer les points initiaux et le type 'periodic'.
                            
                        # 4. Créer la spline B-spline cubique (k=3 par défaut)
                        # axis=0 (par défaut) signifie qu'elle interpole le long de l'axe des points (le temps t)
                        # y est maintenant la forme (N_points, 2)
                        spl = make_interp_spline(t, pts_array, k=3, bc_type=bc)
                        
                        # 5. Générer de nombreux nouveaux points sur la courbe lisse
                        N_POINTS = max(100, 50 * len(t)) # Générer au moins 100 points ou 50x les points initiaux
                        t_new = np.linspace(t.min(), t.max(), N_POINTS)
                        
                        # 6. Calculer les nouvelles coordonnées lissées
                        # spl(t_new) retourne un tableau (N_POINTS, 2)
                        pts_array_smooth = spl(t_new)
                        
                        # Remplacer le tableau de points d'origine
                        pts_array = pts_array_smooth
                        
                    except Exception as e:
                        print(f"Spline interpolation failed: {e}. Falling back to original points.")
                        # Si l'interpolation échoue (par ex., scipy non importé ou < 3 points), on continue
                        pass
                # --- FIN DE LA NOUVELLE LOGIQUE ---
                
                # Convert back to integer coordinates
                # La nouvelle array 'pts_array' contient maintenant tous les points de la spline
                pts = pts_array.astype(np.int32).reshape((-1, 1, 2))
                
                # Dessin du remplissage et de la ligne (la plus longue liste de points garantit la douceur)
                if fill_color:
                    cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
                
                # close_path est toujours True/False pour cv2.polylines (dessine la ligne entre le premier et le dernier point)
                # Note : Avec 'periodic', le dernier point généré est très proche du premier, 
                # donc close_path=True avec polylines garantit la fermeture complète.
                cv2.polylines(img, [pts], close_path, color, stroke_width, cv2.LINE_AA)
                if len(pts_list) < 2:
                    return
                
                # Convert to numpy array
                pts_array = np.array(pts_list, dtype=np.float32)
                
                # --- NOUVELLE LOGIQUE D'INTERPOLATION PAR SPLINE (R3) ---
                smoothing_enabled = shape_config.get('smooth_polygon', True)
                if smoothing_enabled and len(pts_array) >= 3:
                    try:
                        # 1. Préparer les coordonnées (x et y)
                        x = pts_array[:, 0]
                        y = pts_array[:, 1]
                        
                        # 2. Créer un paramètre de temps 't' pour l'interpolation
                        # Ceci est l'abscisse sur laquelle la spline est construite
                        t = np.arange(len(x))
                        
                        # Si le chemin est fermé, ajuster les points pour une boucle parfaite
                        if close_path:
                            # Ajouter le premier point à la fin pour fermer la boucle de manière fluide
                            x = np.append(x, x[0])
                            y = np.append(y, y[0])
                            t = np.arange(len(x))
                        
                        # 3. Créer les splines pour x et y séparément
                        # k=3 pour une spline cubique (R3)
                        spl_x = make_interp_spline(t, x, k=3)
                        spl_y = make_interp_spline(t, y, k=3)
                        
                        # 4. Générer de nombreux nouveaux points (par exemple 100x le nombre initial)
                        # Plus N_POINTS est grand, plus la courbe sera lisse
                        N_POINTS = 50 * len(t)
                        t_new = np.linspace(t.min(), t.max(), N_POINTS)
                        
                        # 5. Calculer les nouvelles coordonnées lissées
                        x_smooth = spl_x(t_new)
                        y_smooth = spl_y(t_new)
                        
                        # Remplacer le tableau de points d'origine par les points lissés
                        pts_array = np.vstack((x_smooth, y_smooth)).T
                        
                    except Exception as e:
                        # En cas d'erreur (ex: problème d'importation de scipy ou points dégénérés)
                        print(f"Spline interpolation failed: {e}. Falling back to original points.")
                        pass  
                # --- FIN DE LA NOUVELLE LOGIQUE ---
                
                # Convert back to integer coordinates
                # La nouvelle array 'pts_array' contient maintenant tous les points de la spline
                pts = pts_array.astype(np.int32).reshape((-1, 1, 2))
                
                # Draw with enhanced anti-aliasing and LINE_AA for smooth rendering
                if fill_color:
                    # Note : Nous dessinons toujours le polygone FERMÉ si `close_path` est vrai, 
                    # mais le remplissage utilise tous les points générés par la spline.
                    cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
                
                # Draw outline. Le paramètre 'close_path' pour polylines est toujours basé 
                # sur l'intention originale, mais l'utilisation de splines rend la jointure 
                # finale beaucoup plus douce si close_path est True.
                cv2.polylines(img, [pts], close_path, color, stroke_width, cv2.LINE_AA)
            # Handle both formats with pen_up support
            if isinstance(points[0], dict):
                has_pen_up = any(p.get('pen_up', False) for p in points)
                
                if has_pen_up:
                    # Split into segments at pen_up markers
                    segments = []
                    current_segment = []
                    current_segment_closed = False  # Track if current segment should be closed
                    pen_up_points = []  # Track pen_up locations for visual markers
                    
                    for p in points:
                        point_coords = scale_point(p)
                        current_segment.append(point_coords)
                        
                        if p.get('pen_up', False):
                            # Check if this segment should be closed
                            is_closed = p.get('is_closed', False)
                            if current_segment and len(current_segment) > 1:
                                segments.append({
                                    'points': current_segment,
                                    'is_closed': is_closed
                                })
                            # Mark this as a pen_up location
                            pen_up_points.append(point_coords)
                            current_segment = []
                            current_segment_closed = False
                    
                    # Add remaining segment if any
                    if current_segment and len(current_segment) > 1:
                        segments.append({
                            'points': current_segment,
                            'is_closed': current_segment_closed
                        })
                    
                    # Draw each segment with appropriate closing behavior
                    for segment_info in segments:
                        segment = segment_info['points']
                        should_close = segment_info['is_closed']
                        if len(segment) > 1:
                            draw_smooth_polygon(segment, should_close)
                    
                    # Add visual markers at pen_up points (optional, can be configured)
                    if shape_config.get('show_pen_up_markers', False):
                        marker_color = shape_config.get('pen_up_marker_color', (200, 200, 200))
                        marker_size_ratio = shape_config.get('pen_up_marker_size_ratio', PEN_UP_MARKER_SIZE_RATIO)
                        marker_size = int(stroke_width * marker_size_ratio)
                        for px, py in pen_up_points:
                            cv2.circle(img, (px, py), marker_size, marker_color, -1, cv2.LINE_AA)
                else:
                    points_list = [scale_point(p) for p in points]
                    draw_smooth_polygon(points_list, True)
            else:
                scaled_points = [scale_point(p) for p in points]
                draw_smooth_polygon(scaled_points, True)
    
    elif shape_type == 'line':
        start = shape_config.get('start', [x / scale_factor - size, y / scale_factor])
        end = shape_config.get('end', [x / scale_factor + size, y / scale_factor])
        pt1 = (int(start[0] * scale_factor), int(start[1] * scale_factor))
        pt2 = (int(end[0] * scale_factor), int(end[1] * scale_factor))
        cv2.line(img, pt1, pt2, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'arrow':
        start = shape_config.get('start', [x / scale_factor - size, y / scale_factor])
        end = shape_config.get('end', [x / scale_factor + size, y / scale_factor])
        arrow_size = shape_config.get('arrow_size', 20) * scale_factor
        arrow_type = shape_config.get('arrow_type', 'straight')
        
        if arrow_type == 'curved':
            _draw_curved_arrow(img, start, end, arrow_size, color, fill_color, stroke_width, shape_config, scale_factor)
        elif arrow_type == 'circular':
            _draw_circular_arrow(img, position, size, arrow_size, color, fill_color, stroke_width, shape_config, scale_factor)
        else:
            # Straight arrow with perfect rendering
            pt1 = (int(start[0] * scale_factor), int(start[1] * scale_factor))
            pt2 = (int(end[0] * scale_factor), int(end[1] * scale_factor))
            
            angle = np.arctan2(end[1] - start[1], end[0] - start[0])
            arrow_angle = np.pi / 6
            
            p1 = (
                int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
            )
            p2 = (
                int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
            )
            
            # Draw arrow head with fill
            if fill_color:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
            cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
            cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)
            
            # Draw shaft
            cv2.line(img, pt1, pt2, color, stroke_width, cv2.LINE_AA)
    
    # Downscale to target resolution with high-quality interpolation
    img_final = cv2.resize(img, (target_width, target_height), interpolation=cv2.INTER_AREA)
    
    return img_final


def draw_arrow_progressive(canvas, arrow_config, progress, target_width, target_height):
    """Draw an arrow progressively with perfect rendering quality.
    
    Args:
        canvas: Canvas to draw on (numpy array, BGR format)
        arrow_config: Dictionary with arrow configuration
        progress: Progress from 0 to 1
        target_width: Canvas width
        target_height: Canvas height
        
    Returns:
        Canvas with progressively drawn arrow
    """
    result = canvas.copy()
    progress = max(0.0, min(1.0, progress))
    
    if progress <= 0:
        return result
    
    # Use supersampling for smooth progressive drawing
    scale_factor = 2
    result_hires = cv2.resize(result, (target_width * scale_factor, target_height * scale_factor), 
                              interpolation=cv2.INTER_CUBIC)
    
    start = arrow_config.get('start', [100, 100])
    end = arrow_config.get('end', [700, 100])
    color = arrow_config.get('color', (0, 0, 0))
    fill_color = arrow_config.get('fill_color', None)
    stroke_width = int(arrow_config.get('stroke_width', 2) * scale_factor)
    arrow_size = arrow_config.get('arrow_size', 20) * scale_factor
    
    def hex_to_bgr(color_value):
        if isinstance(color_value, str) and color_value.startswith('#'):
            hex_color = color_value.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return (rgb[2], rgb[1], rgb[0])
        elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:
            return (color_value[2], color_value[1], color_value[0])
        return color_value

    color = hex_to_bgr(color)
    if fill_color:
        fill_color = hex_to_bgr(fill_color)
    
    # Scale coordinates
    pt1 = (int(start[0] * scale_factor), int(start[1] * scale_factor))
    pt2 = (int(end[0] * scale_factor), int(end[1] * scale_factor))
    
    current_x = start[0] * scale_factor + progress * (end[0] - start[0]) * scale_factor
    current_y = start[1] * scale_factor + progress * (end[1] - start[1]) * scale_factor
    pt_current = (int(current_x), int(current_y))
    
    # Draw shaft with anti-aliasing
    cv2.line(result_hires, pt1, pt_current, color, stroke_width, cv2.LINE_AA)
    
    # Draw arrow head progressively
    if progress >= 0.8:
        head_progress = (progress - 0.8) / 0.2
        head_progress = max(0.0, min(1.0, head_progress))
        
        angle = np.arctan2(end[1] - start[1], end[0] - start[0])
        arrow_angle = np.pi / 6
        
        p1 = (
            int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
        )
        p2 = (
            int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
        )
        
        if head_progress < 0.5:
            line_progress = head_progress / 0.5
            p1_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p1[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p1[1]))
            )
            cv2.line(result_hires, pt2, p1_partial, color, stroke_width, cv2.LINE_AA)
        else:
            cv2.line(result_hires, pt2, p1, color, stroke_width, cv2.LINE_AA)
            
            line_progress = (head_progress - 0.5) / 0.5
            p2_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p2[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p2[1]))
            )
            cv2.line(result_hires, pt2, p2_partial, color, stroke_width, cv2.LINE_AA)
            
            if fill_color and line_progress >= 0.95:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(result_hires, [arrow_pts], fill_color, cv2.LINE_AA)
    
    # Downscale with high-quality interpolation
    result_final = cv2.resize(result_hires, (target_width, target_height), interpolation=cv2.INTER_AREA)
    
    return result_final


def _draw_curved_arrow(img, start, end, arrow_size, color, fill_color, stroke_width, shape_config, scale_factor=1):
    """Draw a curved arrow using quadratic Bezier curve with perfect quality."""
    control_point = shape_config.get('control_point', None)
    
    if control_point is None:
        curve_offset = shape_config.get('curve_offset', 0.3)
        curve_direction = shape_config.get('curve_direction', 'auto')
        
        mid_x = (start[0] + end[0]) / 2
        mid_y = (start[1] + end[1]) / 2
        
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            length = 1
        
        perp_x = -dy / length
        perp_y = dx / length
        
        if curve_direction == 'auto':
            offset_dist = length * curve_offset
        elif curve_direction == 'up':
            offset_dist = -abs(length * curve_offset)
            perp_x, perp_y = 0, -1
        elif curve_direction == 'down':
            offset_dist = abs(length * curve_offset)
            perp_x, perp_y = 0, 1
        elif curve_direction == 'left':
            offset_dist = -abs(length * curve_offset)
            perp_x, perp_y = -1, 0
        elif curve_direction == 'right':
            offset_dist = abs(length * curve_offset)
            perp_x, perp_y = 1, 0
        else:
            offset_dist = length * curve_offset
        
        control_point = [
            mid_x + perp_x * offset_dist,
            mid_y + perp_y * offset_dist
        ]
    
    # Scale coordinates
    start_scaled = [start[0] * scale_factor, start[1] * scale_factor]
    end_scaled = [end[0] * scale_factor, end[1] * scale_factor]
    control_scaled = [control_point[0] * scale_factor, control_point[1] * scale_factor]
    
    # Generate smooth curve with adaptive point count
    dx = end_scaled[0] - start_scaled[0]
    dy = end_scaled[1] - start_scaled[1]
    straight_dist = math.sqrt(dx*dx + dy*dy)
    num_points = max(100, min(500, int(straight_dist / 2)))
    
    curve_points = []
    for i in range(num_points + 1):
        t = i / num_points
        x = (1-t)**2 * start_scaled[0] + 2*(1-t)*t * control_scaled[0] + t**2 * end_scaled[0]
        y = (1-t)**2 * start_scaled[1] + 2*(1-t)*t * control_scaled[1] + t**2 * end_scaled[1]
        curve_points.append((int(x), int(y)))
    
    # Draw smooth curve
    for i in range(len(curve_points) - 1):
        cv2.line(img, curve_points[i], curve_points[i+1], color, stroke_width, cv2.LINE_AA)
    
    # Draw arrow head
    pt2 = curve_points[-1]
    if len(curve_points) >= 2:
        pt_before = curve_points[-2]
        angle = np.arctan2(pt2[1] - pt_before[1], pt2[0] - pt_before[0])
    else:
        angle = np.arctan2(end_scaled[1] - start_scaled[1], end_scaled[0] - start_scaled[0])
    
    arrow_angle = np.pi / 6
    p1 = (
        int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
        int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
    )
    p2 = (
        int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
        int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
    )
    
    if fill_color:
        arrow_pts = np.array([pt2, p1, p2], np.int32)
        arrow_pts = arrow_pts.reshape((-1, 1, 2))
        cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
    cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
    cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)


def _draw_circular_arrow(img, center, radius, arrow_size, color, fill_color, stroke_width, shape_config, scale_factor=1):
    """Draw circular refresh arrows with perfect quality."""
    cx = center.get('x', img.shape[1] // (2 * scale_factor)) * scale_factor
    cy = center.get('y', img.shape[0] // (2 * scale_factor)) * scale_factor
    radius_scaled = radius * scale_factor
    
    num_arrows = shape_config.get('num_arrows', 3)
    arc_angle = shape_config.get('arc_angle', 100)
    gap_angle = shape_config.get('gap_angle', 20)
    clockwise = shape_config.get('clockwise', True)
    
    total_angle = 360 / num_arrows
    
    for i in range(num_arrows):
        start_angle_deg = i * total_angle
        
        if clockwise:
            arc_start = start_angle_deg + gap_angle/2
            arc_end = start_angle_deg + total_angle - gap_angle/2
        else:
            arc_start = start_angle_deg + total_angle - gap_angle/2
            arc_end = start_angle_deg + gap_angle/2
        
        angle_range = arc_end - arc_start
        arc_length = radius_scaled * math.radians(abs(angle_range))
        num_points = max(100, min(500, int(arc_length / 2)))
        
        arc_points = []
        for j in range(num_points + 1):
            t = j / num_points
            angle_deg = arc_start + t * angle_range
            angle_rad = math.radians(angle_deg)
            
            x = cx + radius_scaled * math.cos(angle_rad)
            y = cy + radius_scaled * math.sin(angle_rad)
            arc_points.append((int(x), int(y)))
        
        # Draw smooth arc
        for j in range(len(arc_points) - 1):
            cv2.line(img, arc_points[j], arc_points[j+1], color, stroke_width, cv2.LINE_AA)
        
        # Draw arrow head
        if len(arc_points) >= 2:
            pt2 = arc_points[-1]
            pt_before = arc_points[-2]
            
            angle = np.arctan2(pt2[1] - pt_before[1], pt2[0] - pt_before[0])
            arrow_angle = np.pi / 6
            
            p1 = (
                int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
            )
            p2 = (
                int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
            )
            
            if fill_color:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
            cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
            cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)


__all__ = [
    'scale_shape_config',
    'render_shape_to_image',
    'draw_arrow_progressive',
]