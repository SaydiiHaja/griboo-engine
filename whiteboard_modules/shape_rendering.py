"""
Shape Rendering Module

Shape rendering functions for whiteboard animator.

Contains all shape-related functions extracted from whiteboard_animator.py for modularity.

This module contains functions for:
- Shape configuration scaling
- Rendering geometric shapes (circles, rectangles, triangles, polygons, lines, arrows)
- Progressive arrow drawing
"""

import cv2
import numpy as np
import math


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
        # Validate format before scaling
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
    """Render geometric shapes to an image using OpenCV.
    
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
            - start: Start point for line/arrow [x, y]
            - end: End point for line/arrow [x, y]
            - arrow_size: Arrow head size for arrow type (default: 20)
        target_width: Canvas width
        target_height: Canvas height
        
    Returns:
        numpy array (BGR format) with rendered shape on white background
    """
    # Create a white canvas
    img = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255
    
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
    stroke_width = shape_config.get('stroke_width', 2)
    position = shape_config.get('position', {'x': target_width // 2, 'y': target_height // 2})
    size = shape_config.get('size', 100)
    
    # Extract position
    x = int(position.get('x', target_width // 2))
    y = int(position.get('y', target_height // 2))
    
    # Draw based on shape type with anti-aliasing for smooth appearance
    if shape_type == 'circle':
        radius = int(size)
        if fill_color:
            cv2.circle(img, (x, y), radius, fill_color, -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), radius, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'rectangle':
        width = shape_config.get('width', size)
        height = shape_config.get('height', size)
        x1 = int(x - width // 2)
        y1 = int(y - height // 2)
        x2 = int(x + width // 2)
        y2 = int(y + height // 2)
        if fill_color:
            cv2.rectangle(img, (x1, y1), (x2, y2), fill_color, -1, cv2.LINE_AA)
        cv2.rectangle(img, (x1, y1), (x2, y2), color, stroke_width, cv2.LINE_AA)
    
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
            cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
        cv2.polylines(img, [pts], True, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'polygon':
        points = shape_config.get('points', [])
        if points:
            # Helper to draw polygon points with anti-aliasing for smooth edges
            def draw_polygon_points(pts_list, close_path):
                pts = np.array(pts_list, np.int32)
                pts = pts.reshape((-1, 1, 2))
                if fill_color:
                    cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
                cv2.polylines(img, [pts], close_path, color, stroke_width, cv2.LINE_AA)
            
            # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]
            if isinstance(points[0], dict):
                # Dict format may have pen_up markers for SVG paths with segments
                # Check if any point has pen_up marker
                has_pen_up = any(p.get('pen_up', False) for p in points)
                
                if has_pen_up:
                    # Split into segments at pen_up markers
                    # pen_up on a point means "lift pen before drawing to this point"  
                    # This point starts a new disconnected segment
                    segments = []
                    current_segment = []
                    for p in points:
                        # Extract coordinates once to avoid duplication
                        point_coords = [int(p['x']), int(p['y'])]
                        
                        if p.get('pen_up', False):
                            # Save current segment (if any) and start new segment with this point
                            if current_segment:
                                segments.append(current_segment)
                            # Always start new segment with the pen_up point
                            current_segment = [point_coords]
                        else:
                            # Continue current segment
                            current_segment.append(point_coords)
                    # Don't forget the last segment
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
        cv2.line(img, pt1, pt2, color, stroke_width, cv2.LINE_AA)
    
    elif shape_type == 'arrow':
        start = shape_config.get('start', [x - size, y])
        end = shape_config.get('end', [x + size, y])
        arrow_size = shape_config.get('arrow_size', 20)
        arrow_type = shape_config.get('arrow_type', 'straight')  # straight, curved, circular
        
        if arrow_type == 'curved':
            # Curved arrow using Bezier curve
            _draw_curved_arrow(img, start, end, arrow_size, color, fill_color, stroke_width, shape_config)
        elif arrow_type == 'circular':
            # Circular refresh arrow (3 arrows in circle)
            _draw_circular_arrow(img, position, size, arrow_size, color, fill_color, stroke_width, shape_config)
        else:
            # Straight arrow (default)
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
            
            # Draw arrow head FIRST (before shaft) with anti-aliasing for smooth appearance
            if fill_color:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
            cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
            cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)
            
            # Draw main line (shaft) AFTER head with anti-aliasing
            cv2.line(img, pt1, pt2, color, stroke_width, cv2.LINE_AA)
    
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


def _draw_curved_arrow(img, start, end, arrow_size, color, fill_color, stroke_width, shape_config):
    """Draw a curved arrow using quadratic Bezier curve.
    
    Args:
        img: Canvas to draw on
        start: Start point [x, y]
        end: End point [x, y]
        arrow_size: Size of arrow head
        color: Arrow color (BGR)
        fill_color: Fill color for arrow head (BGR or None)
        stroke_width: Line thickness
        shape_config: Configuration dict that may contain:
            - control_point: Explicit control point [x, y] for Bezier curve
            - curve_offset: Offset multiplier for automatic control point (default: 0.3)
            - curve_direction: 'up', 'down', 'left', 'right', or 'auto' (default: 'auto')
    """
    # Get or calculate control point for the Bezier curve
    control_point = shape_config.get('control_point', None)
    
    if control_point is None:
        # Auto-generate control point
        curve_offset = shape_config.get('curve_offset', 0.3)
        curve_direction = shape_config.get('curve_direction', 'auto')
        
        # Calculate midpoint
        mid_x = (start[0] + end[0]) / 2
        mid_y = (start[1] + end[1]) / 2
        
        # Calculate perpendicular offset based on direction
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            length = 1  # Avoid division by zero
        
        # Perpendicular vector
        perp_x = -dy / length
        perp_y = dx / length
        
        # Determine offset direction
        if curve_direction == 'auto':
            # Auto: curve upward relative to arrow direction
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
    
    # Generate points along the Bezier curve
    # SMOOTHNESS FIX: Increase points for smoother curves
    # Calculate approximate curve length for adaptive point count
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    straight_dist = math.sqrt(dx*dx + dy*dy)
    # Use more points for longer curves (1 point per 2 pixels, min 50, max 200)
    num_points = max(50, min(200, int(straight_dist / 2)))
    
    curve_points = []
    for i in range(num_points + 1):
        t = i / num_points
        # Quadratic Bezier formula: B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2
        x = (1-t)**2 * start[0] + 2*(1-t)*t * control_point[0] + t**2 * end[0]
        y = (1-t)**2 * start[1] + 2*(1-t)*t * control_point[1] + t**2 * end[1]
        curve_points.append((int(x), int(y)))
    
    # Draw the curved path with anti-aliasing for smoother appearance
    for i in range(len(curve_points) - 1):
        cv2.line(img, curve_points[i], curve_points[i+1], color, stroke_width, cv2.LINE_AA)
    
    # Draw arrow head at the end
    pt2 = curve_points[-1]
    # Calculate angle from the last two points for proper arrow head orientation
    if len(curve_points) >= 2:
        pt_before = curve_points[-2]
        angle = np.arctan2(pt2[1] - pt_before[1], pt2[0] - pt_before[0])
    else:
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
    
    # Draw arrow head with anti-aliasing for smoother appearance
    if fill_color:
        arrow_pts = np.array([pt2, p1, p2], np.int32)
        arrow_pts = arrow_pts.reshape((-1, 1, 2))
        cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
    cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
    cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)


def _draw_circular_arrow(img, center, radius, arrow_size, color, fill_color, stroke_width, shape_config):
    """Draw circular refresh arrows (3 curved arrows forming a circle).
    
    Args:
        img: Canvas to draw on
        center: Center position dict with x, y
        radius: Radius of the circular pattern
        arrow_size: Size of arrow heads
        color: Arrow color (BGR)
        fill_color: Fill color for arrow heads (BGR or None)
        stroke_width: Line thickness
        shape_config: Configuration dict that may contain:
            - num_arrows: Number of arrows in circle (default: 3)
            - arc_angle: Angle of each arc in degrees (default: 100)
            - gap_angle: Gap between arrows in degrees (default: 20)
            - clockwise: Direction of arrows (default: True)
    """
    cx = center.get('x', img.shape[1] // 2)
    cy = center.get('y', img.shape[0] // 2)
    
    num_arrows = shape_config.get('num_arrows', 3)
    arc_angle = shape_config.get('arc_angle', 100)  # degrees
    gap_angle = shape_config.get('gap_angle', 20)  # degrees
    clockwise = shape_config.get('clockwise', True)
    
    # Calculate angle for each arrow segment
    total_angle = 360 / num_arrows
    
    for i in range(num_arrows):
        # Starting angle for this arrow
        start_angle_deg = i * total_angle
        
        # Arc spans from start_angle to (start_angle + arc_angle)
        if clockwise:
            arc_start = start_angle_deg + gap_angle/2
            arc_end = start_angle_deg + total_angle - gap_angle/2
        else:
            arc_start = start_angle_deg + total_angle - gap_angle/2
            arc_end = start_angle_deg + gap_angle/2
        
        # Generate points along the arc
        # SMOOTHNESS FIX: Increase number of points based on arc length for smoother curves
        # Calculate arc length = radius * angle (in radians)
        arc_length = radius * math.radians(abs(angle_range))
        # Use 1 point per 2 pixels of arc length (minimum 40, maximum 200)
        num_points = max(40, min(200, int(arc_length / 2)))
        
        arc_points = []
        angle_range = arc_end - arc_start
        
        for j in range(num_points + 1):
            t = j / num_points
            angle_deg = arc_start + t * angle_range
            angle_rad = math.radians(angle_deg)
            
            x = cx + radius * math.cos(angle_rad)
            y = cy + radius * math.sin(angle_rad)
            arc_points.append((int(x), int(y)))
        
        # Draw the arc with anti-aliasing for smoother appearance
        # Use cv2.LINE_AA for anti-aliased lines (smoother, less jagged)
        for j in range(len(arc_points) - 1):
            cv2.line(img, arc_points[j], arc_points[j+1], color, stroke_width, cv2.LINE_AA)
        
        # Draw arrow head at the end of the arc
        if len(arc_points) >= 2:
            pt2 = arc_points[-1]
            pt_before = arc_points[-2]
            
            # Calculate tangent angle for arrow head
            angle = np.arctan2(pt2[1] - pt_before[1], pt2[0] - pt_before[0])
            arrow_angle = np.pi / 6  # 30 degrees
            
            p1 = (
                int(pt2[0] - arrow_size * np.cos(angle - arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle - arrow_angle))
            )
            p2 = (
                int(pt2[0] - arrow_size * np.cos(angle + arrow_angle)),
                int(pt2[1] - arrow_size * np.sin(angle + arrow_angle))
            )
            
            # Draw arrow head with anti-aliasing for smoother appearance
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
