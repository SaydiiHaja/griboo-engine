""""""

Shape Rendering ModuleShape rendering functions for whiteboard animator.



Contains all shape-related functions extracted from whiteboard_animator.py for modularity.This module contains functions for:

"""- Shape configuration scaling

import numpy as np- Rendering geometric shapes (circles, rectangles, triangles, polygons, lines, arrows)

import cv2- Progressive arrow drawing

"""

def render_shape_to_image(shape_config, target_width, target_height):

    """Render geometric shapes to an image using OpenCV.import cv2

    Args:import numpy as np

        shape_config: Dictionary with shape configuration

        target_width: Canvas width

        target_height: Canvas heightdef scale_shape_config(shape_config, scale_x, scale_y):

    Returns:    """Scale shape configuration properties for resolution adaptation.

        numpy array (BGR format) with rendered shape on white background    

    """    Args:

    img = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255        shape_config: Shape configuration dictionary to scale

    def parse_color(color_value):        scale_x: Horizontal scale factor

        if isinstance(color_value, str) and color_value.startswith('#'):        scale_y: Vertical scale factor

            hex_color = color_value.lstrip('#')        

            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))    Returns:

            return (rgb[2], rgb[1], rgb[0])        Scaled copy of shape_config

        elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:    """

            return (color_value[2], color_value[1], color_value[0])    # Create a copy to avoid modifying the original

        return color_value    scaled_config = shape_config.copy()

    shape_type = shape_config.get('shape', 'circle')    

    color = parse_color(shape_config.get('color', (0, 0, 0)))    # Scale polygon points

    fill_color = shape_config.get('fill_color', None)    if scaled_config.get('shape') == 'polygon' and 'points' in scaled_config:

    if fill_color:        points = scaled_config['points']

        fill_color = parse_color(fill_color)        

    stroke_width = shape_config.get('stroke_width', 2)        # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]

    position = shape_config.get('position', {'x': target_width // 2, 'y': target_height // 2})        # Validate format before scaling

    size = shape_config.get('size', 100)        if points:

    x = int(position.get('x', target_width // 2))            if isinstance(points[0], dict) and 'x' in points[0] and 'y' in points[0]:

    y = int(position.get('y', target_height // 2))                scaled_config['points'] = [{**p, 'x': p['x'] * scale_x, 'y': p['y'] * scale_y} for p in points]

    if shape_type == 'circle':            elif isinstance(points[0], (list, tuple)) and len(points[0]) >= 2:

        radius = int(size)                scaled_config['points'] = [[p[0] * scale_x, p[1] * scale_y] for p in points]

        if fill_color:            else:

            cv2.circle(img, (x, y), radius, fill_color, -1)                print(f"    ⚠️ Warning: Cannot scale polygon points - unexpected format")

        cv2.circle(img, (x, y), radius, color, stroke_width)    

    elif shape_type == 'rectangle':    # Scale position if present in shape_config

        width = shape_config.get('width', size)    if 'position' in scaled_config:

        height = shape_config.get('height', size)        pos = scaled_config['position']

        x1 = int(x - width // 2)        scaled_config['position'] = {

        y1 = int(y - height // 2)            'x': pos.get('x', 0) * scale_x,

        x2 = int(x + width // 2)            'y': pos.get('y', 0) * scale_y

        y2 = int(y + height // 2)        }

        if fill_color:    

            cv2.rectangle(img, (x1, y1), (x2, y2), fill_color, -1)    # Scale size/dimensions

        cv2.rectangle(img, (x1, y1), (x2, y2), color, stroke_width)    if 'size' in scaled_config:

    elif shape_type == 'triangle':        scaled_config['size'] = scaled_config['size'] * min(scale_x, scale_y)

        SQRT_3_OVER_2 = 0.866025403784    if 'width' in scaled_config:

        h = int(size * SQRT_3_OVER_2)        scaled_config['width'] = scaled_config['width'] * scale_x

        pts = np.array([    if 'height' in scaled_config:

            [x, y - int(2*h/3)],        scaled_config['height'] = scaled_config['height'] * scale_y

            [x - int(size/2), y + int(h/3)],    

            [x + int(size/2), y + int(h/3)]    # Scale line/arrow coordinates

        ], np.int32)    if 'start' in scaled_config:

        if fill_color:        start = scaled_config['start']

            cv2.fillPoly(img, [pts], fill_color)        if isinstance(start, (list, tuple)) and len(start) == 2:

        cv2.polylines(img, [pts], isClosed=True, color=color, thickness=stroke_width)            scaled_config['start'] = [start[0] * scale_x, start[1] * scale_y]

    elif shape_type == 'polygon':    if 'end' in scaled_config:

        points = shape_config.get('points', [])        end = scaled_config['end']

        pts = np.array(points, np.int32)        if isinstance(end, (list, tuple)) and len(end) == 2:

        if fill_color:            scaled_config['end'] = [end[0] * scale_x, end[1] * scale_y]

            cv2.fillPoly(img, [pts], fill_color)    

        cv2.polylines(img, [pts], isClosed=True, color=color, thickness=stroke_width)    # Scale arrow head size

    elif shape_type == 'line':    if 'arrow_size' in scaled_config:

        start = shape_config.get('start', [x, y])        scaled_config['arrow_size'] = scaled_config['arrow_size'] * min(scale_x, scale_y)

        end = shape_config.get('end', [x+size, y])    

        cv2.line(img, tuple(start), tuple(end), color, stroke_width)    return scaled_config

    elif shape_type == 'arrow':

        start = shape_config.get('start', [x, y])

        end = shape_config.get('end', [x+size, y])def render_shape_to_image(shape_config, target_width, target_height):

        arrow_size = shape_config.get('arrow_size', 20)    """Render geometric shapes to an image using OpenCV.

        cv2.line(img, tuple(start), tuple(end), color, stroke_width)    

        angle = np.arctan2(end[1] - start[1], end[0] - start[0])    Args:

        arrow_angle = np.pi / 6        shape_config: Dictionary with shape configuration:

        p1 = (            - shape: Shape type ("circle", "rectangle", "triangle", "polygon", "line", "arrow")

            int(end[0] - arrow_size * np.cos(angle - arrow_angle)),            - color: Shape color as RGB tuple or hex string (default: (0, 0, 0) black)

            int(end[1] - arrow_size * np.sin(angle - arrow_angle))            - fill_color: Fill color as RGB tuple or hex string (default: None - no fill)

        )            - stroke_width: Line thickness in pixels (default: 2)

        p2 = (            - position: Dict with x, y for shape center/start (default: canvas center)

            int(end[0] - arrow_size * np.cos(angle + arrow_angle)),            - size: Size parameter (radius for circle, width/height for rectangle, etc.)

            int(end[1] - arrow_size * np.sin(angle + arrow_angle))            - width: Width for rectangle (alternative to size)

        )            - height: Height for rectangle (alternative to size)

        cv2.line(img, end, p1, color, stroke_width)            - points: List of points for polygon [[x1, y1], [x2, y2], ...]

        cv2.line(img, end, p2, color, stroke_width)            - start: Start point for line/arrow [x, y]

    return img            - end: End point for line/arrow [x, y]

            - arrow_size: Arrow head size for arrow type (default: 20)

def draw_arrow_progressive(canvas, arrow_config, progress, target_width, target_height):        target_width: Canvas width

    """Draw an arrow progressively from start to a point along the path."""        target_height: Canvas height

    result = canvas.copy()        

    if progress <= 0:    Returns:

        return result        numpy array (BGR format) with rendered shape on white background

    start = arrow_config.get('start', [100, 100])    """

    end = arrow_config.get('end', [700, 100])    # Create a white canvas

    color = arrow_config.get('color', (0, 0, 0))    img = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255

    fill_color = arrow_config.get('fill_color', None)    

    stroke_width = arrow_config.get('stroke_width', 2)    # Helper function to convert hex color to BGR

    arrow_size = arrow_config.get('arrow_size', 20)    def parse_color(color_value):

    def hex_to_bgr(hex_color):        if isinstance(color_value, str) and color_value.startswith('#'):

        if isinstance(hex_color, str) and hex_color.startswith('#'):            # Convert hex to RGB then to BGR

            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))            hex_color = color_value.lstrip('#')

            return (rgb[2], rgb[1], rgb[0])            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        elif isinstance(hex_color, (list, tuple)) and len(hex_color) == 3:            return (rgb[2], rgb[1], rgb[0])  # BGR for OpenCV

            return (hex_color[2], hex_color[1], hex_color[0])        elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:

        return hex_color            # Assume RGB, convert to BGR

    color = hex_to_bgr(color)            return (color_value[2], color_value[1], color_value[0])

    if fill_color:        return color_value

        fill_color = hex_to_bgr(fill_color)    

    pt1 = (int(start[0]), int(start[1]))    # Extract configuration

    current_x = start[0] + progress * (end[0] - start[0])    shape_type = shape_config.get('shape', 'circle')

    current_y = start[1] + progress * (end[1] - start[1])    color = parse_color(shape_config.get('color', (0, 0, 0)))

    pt_current = (int(current_x), int(current_y))    fill_color = shape_config.get('fill_color', None)

    cv2.line(result, pt1, pt_current, color, stroke_width)    if fill_color:

    if progress >= 0.8:        fill_color = parse_color(fill_color)

        head_progress = (progress - 0.8) / 0.2    stroke_width = shape_config.get('stroke_width', 2)

        pt2 = (int(end[0]), int(end[1]))    position = shape_config.get('position', {'x': target_width // 2, 'y': target_height // 2})

        angle = np.arctan2(end[1] - start[1], end[0] - start[0])    size = shape_config.get('size', 100)

        arrow_angle = np.pi / 6    

        p1 = (    # Extract position

            int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),    x = int(position.get('x', target_width // 2))

            int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))    y = int(position.get('y', target_height // 2))

        )    

        p2 = (    # Draw based on shape type

            int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),    if shape_type == 'circle':

            int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))        radius = int(size)

        )        if fill_color:

        cv2.line(result, pt2, p1, color, stroke_width)            cv2.circle(img, (x, y), radius, fill_color, -1)

        cv2.line(result, pt2, p2, color, stroke_width)        cv2.circle(img, (x, y), radius, color, stroke_width)

    return result    

    elif shape_type == 'rectangle':
        width = shape_config.get('width', size)
        height = shape_config.get('height', size)
        x1 = int(x - width // 2)
        y1 = int(y - height // 2)
        x2 = int(x + width // 2)
        y2 = int(y + height // 2)
        if fill_color:
            cv2.rectangle(img, (x1, y1), (x2, y2), fill_color, -1)
        cv2.rectangle(img, (x1, y1), (x2, y2), color, stroke_width)
    
    elif shape_type == 'triangle':
        # Equilateral triangle
        SQRT_3_OVER_2 = 0.866025403784  # sqrt(3)/2 for equilateral triangle height
        h = int(size * SQRT_3_OVER_2)  # height = size * sqrt(3)/2
        pts = np.array([
            [x, y - int(2*h/3)],  # top
            [x - int(size/2), y + int(h/3)],  # bottom left
            [x + int(size/2), y + int(h/3)]   # bottom right
        ], np.int32)
        pts = pts.reshape((-1, 1, 2))
        if fill_color:
            cv2.fillPoly(img, [pts], fill_color)
        cv2.polylines(img, [pts], True, color, stroke_width)
    
    elif shape_type == 'polygon':
        points = shape_config.get('points', [])
        if points:
            # Helper to draw polygon points
            def draw_polygon_points(pts_list, close_path):
                pts = np.array(pts_list, np.int32)
                pts = pts.reshape((-1, 1, 2))
                if fill_color:
                    cv2.fillPoly(img, [pts], fill_color)
                cv2.polylines(img, [pts], close_path, color, stroke_width)
            
            # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]
            if isinstance(points[0], dict):
                # Dict format may have pen_up markers for SVG paths with segments
                # Check if any point has pen_up marker
                has_pen_up = any(p.get('pen_up', False) for p in points)
                
                if has_pen_up:
                    # Split into segments at pen_up markers
                    segments = []
                    current_segment = []
                    for p in points:
                        current_segment.append([int(p['x']), int(p['y'])])
                        if p.get('pen_up', False):
                            if current_segment:
                                segments.append(current_segment)
                            current_segment = []
                    if current_segment:
                        segments.append(current_segment)
                    
                    # Draw each segment separately (open paths)
                    for segment in segments:
                        if len(segment) > 0:
                            draw_polygon_points(segment, False)
                else:
                    # Simple polygon without pen_up markers (closed path)
                    points_list = [[int(p['x']), int(p['y'])] for p in points]
                    draw_polygon_points(points_list, True)
            else:
                # List format - simple closed polygon
                draw_polygon_points(points, True)
    
    elif shape_type == 'line':
        start = shape_config.get('start', [x - size, y])
        end = shape_config.get('end', [x + size, y])
        pt1 = (int(start[0]), int(start[1]))
        pt2 = (int(end[0]), int(end[1]))
        cv2.line(img, pt1, pt2, color, stroke_width)
    
    elif shape_type == 'arrow':
        start = shape_config.get('start', [x - size, y])
        end = shape_config.get('end', [x + size, y])
        arrow_size = shape_config.get('arrow_size', 20)
        pt1 = (int(start[0]), int(start[1]))
        pt2 = (int(end[0]), int(end[1]))
        
        # Calculate arrow head
        angle = np.arctan2(end[1] - start[1], end[0] - start[0])
        arrow_angle = np.pi / 6  # 30 degrees
        
        # Arrow head points
        p1 = (
            int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
        )
        p2 = (
            int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
        )
        
        # Draw arrow head FIRST (before shaft)
        if fill_color:
            arrow_pts = np.array([pt2, p1, p2], np.int32)
            arrow_pts = arrow_pts.reshape((-1, 1, 2))
            cv2.fillPoly(img, [arrow_pts], fill_color)
        cv2.line(img, pt2, p1, color, stroke_width)
        cv2.line(img, pt2, p2, color, stroke_width)
        
        # Draw main line (shaft) AFTER head
        cv2.line(img, pt1, pt2, color, stroke_width)
    
    return img


def draw_arrow_progressive(canvas, arrow_config, progress, target_width, target_height):
    """Draw an arrow progressively from start to a point along the path.
    
    This function draws an arrow as if writing it, showing only the portion
    from the start point to the current progress point.
    
    Args:
        canvas: Canvas to draw on (numpy array, BGR format)
        arrow_config: Dictionary with arrow configuration:
            - start: Start point [x, y]
            - end: End point [x, y]
            - color: Arrow color as RGB tuple or hex string (default: (0, 0, 0))
            - fill_color: Fill color for arrow head (default: None)
            - stroke_width: Line thickness (default: 2)
            - arrow_size: Arrow head size (default: 20)
        progress: Progress from 0 to 1 (0 = start, 1 = fully drawn)
        target_width: Canvas width
        target_height: Canvas height
        
    Returns:
        Canvas with progressively drawn arrow
    """
    # Always start from a fresh copy
    result = canvas.copy()
    
    # Clamp progress between 0 and 1
    progress = max(0.0, min(1.0, progress))
    
    if progress <= 0:
        return result
    
    # --- Extract configuration ---
    start = arrow_config.get('start', [100, 100])
    end = arrow_config.get('end', [700, 100])
    color = arrow_config.get('color', (0, 0, 0))
    fill_color = arrow_config.get('fill_color', None)
    stroke_width = arrow_config.get('stroke_width', 2)
    arrow_size = arrow_config.get('arrow_size', 20)
    
    # --- Convert color to BGR if hex ---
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
    
    # --- Compute main line progress ---
    pt1 = (int(start[0]), int(start[1]))
    pt2 = (int(end[0]), int(end[1]))
    
    current_x = start[0] + progress * (end[0] - start[0])
    current_y = start[1] + progress * (end[1] - start[1])
    pt_current = (int(current_x), int(current_y))
    
    # Draw main line (shaft)
    cv2.line(result, pt1, pt_current, color, stroke_width)
    
    # --- Draw head progressively after 80% ---
    if progress >= 0.8:
        head_progress = (progress - 0.8) / 0.2  # normalized 0 → 1
        head_progress = max(0.0, min(1.0, head_progress))
        
        angle = np.arctan2(end[1] - start[1], end[0] - start[0])
        arrow_angle = np.pi / 6  # 30 degrees
        
        p1 = (
            int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
        )
        p2 = (
            int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
            int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
        )
        
        if head_progress < 0.5:
            # Draw first half of head (left wing)
            line_progress = head_progress / 0.5
            p1_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p1[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p1[1]))
            )
            cv2.line(result, pt2, p1_partial, color, stroke_width)
        else:
            # Draw full left wing
            cv2.line(result, pt2, p1, color, stroke_width)
            
            # Draw second half (right wing)
            line_progress = (head_progress - 0.5) / 0.5
            p2_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p2[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p2[1]))
            )
            cv2.line(result, pt2, p2_partial, color, stroke_width)
            
            # Fill arrow head if complete
            if fill_color and line_progress >= 0.95:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(result, [arrow_pts], fill_color)
    
    return result

__all__ = [
    'scale_shape_config',
    'render_shape_to_image',
    'draw_arrow_progressive',
]

