import traceback
from .image_processing import draw_hand_on_img
"""
Path Animations Module

This module contains functions extracted from whiteboard_animator.py for better modularity.
Functions are organized by functionality to keep files under 300 lines each.
"""

import os
import sys
import cv2
import numpy as np
import math
from PIL import Image, ImageDraw, ImageFont

# Import constants
try:
    from .constants import (
        PATH_FOLLOW_DEFAULT_JITTER,
        PATH_FOLLOW_DEFAULT_SPEED_VARIATION,
        PATH_FOLLOW_DEFAULT_SAMPLING,
        PATH_FOLLOW_PIXEL_THRESHOLD,
        PATH_FOLLOW_VERTICAL_BAND_SIZE,
        PATH_FOLLOW_DRAW_RADIUS,
        PATH_FOLLOW_PROGRESS_INTERVAL
    )
except ImportError:
    # Fallback constants if module doesn't exist
    PATH_FOLLOW_DEFAULT_JITTER = 2.0
    PATH_FOLLOW_DEFAULT_SPEED_VARIATION = 0.2
    PATH_FOLLOW_DEFAULT_SAMPLING = 2
    PATH_FOLLOW_PIXEL_THRESHOLD = 250
    PATH_FOLLOW_VERTICAL_BAND_SIZE = 50
    PATH_FOLLOW_DRAW_RADIUS = 2
    PATH_FOLLOW_PROGRESS_INTERVAL = 500

# Shape interior fill constants
SHAPE_FILL_CONTENT_THRESHOLD = 255  # Threshold for detecting shape content (non-white pixels)
SHAPE_FILL_SEGMENT_SIZE = 50  # Process multiple pixels per segment for performance
SHAPE_FILL_SEGMENTS_PER_BAND = 5  # Number of segments per band for smooth animation

# Import functions from other whiteboard_modules
try:
    from .utils import (
        load_image_from_url_or_path, euc_dist, preprocess_image,
        preprocess_hand_image, get_extreme_coordinates,
        find_nearest_res, calculate_aspect_ratio_dimensions,
        apply_aspect_ratio_padding, apply_watermark
    )
    from .text_rendering import (
        load_font_config, resolve_font_path,
        calculate_synthetic_bold_stroke,
        format_text_config_for_display, render_text_to_image
    )
    from .shape_rendering import (
        scale_shape_config, render_shape_to_image,
        draw_arrow_progressive
    )
    from .camera_transforms import (
        easing_function, apply_camera_transform,
        generate_camera_sequence_frames, evaluate_bezier_cubic,
        evaluate_bezier_quadratic, evaluate_path_at_time,
        apply_speed_curve, draw_path_progressive, apply_path_animation
    )
except ImportError:
    # Fallback to importing from parent module
    pass

def draw_svg_path_handwriting(
    variables, skip_rate=5, mode='draw',
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    text_config=None
):
    """
    Draw text with SVG path-based handwriting animation.
    Follows actual character stroke order like VideoScribe.
    
    This implements the VideoScribe-style approach:
    1. Text is converted to vector paths
    2. Paths are drawn in sequence with proper stroke order
    3. Progressive masking reveals text as it's drawn
    4. Hand follows the actual character contours
    
    Args:
        variables: AllVariables object with image data
        skip_rate: Frame skip rate for animation speed
        mode: 'draw' for normal drawing, 'eraser' for eraser mode
        text_config: Optional text configuration for path extraction
                     - pause_after_char: frames to pause after each character (default: 0)
                     - pause_after_word: frames to pause after each word (default: 0)
    """
    if mode == 'eraser':
        variables.drawn_frame[:, :, :] = variables.img
    
    # Check if user explicitly disabled SVG path-based drawing
    use_svg_paths = True  # Within this function, we assume user wants SVG
    pause_after_char = 0
    pause_after_word = 0
    
    if text_config:
        use_svg_paths = text_config.get('use_svg_paths', True)
        pause_after_char = text_config.get('pause_after_char', 0)
        pause_after_word = text_config.get('pause_after_word', 0)
    
    # Try to extract paths if enabled and text_config is provided
    use_path_based = False
    drawing_segments = []
    char_boundaries = []  # Track where each character ends
    
    if use_svg_paths and text_config:
        text = text_config.get('text', '')
        font_name = text_config.get('font', 'Arial')
        font_size = text_config.get('size', 32)
        
        # Try to find font file using fontconfig first
        font_path = resolve_font_path(font_name, text_config.get('style', 'normal'))
        
        # If fontconfig didn't work, try to load font to get path
        if not font_path:
            try:
                temp_font = ImageFont.truetype(font_name, font_size)
                # Get font path from PIL font
                if hasattr(temp_font, 'path'):
                    font_path = temp_font.path
            except:
                pass
        
        # Fallback to common font locations
        if not font_path:
            # Try common font locations
            common_paths = [
                f"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                f"/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                f"C:\\Windows\\Fonts\\arial.ttf",
            ]
            for path in common_paths:
                if os.path.exists(path):
                    font_path = path
                    break
        
        # Try to extract character paths
        if font_path and os.path.exists(font_path):
            char_paths = extract_character_paths(text, font_path, font_size)
            if char_paths:
                # Convert to drawing segments
                result = convert_glyph_paths_to_points(
                    char_paths, font_size, text_config, 
                    variables.resize_wd, variables.resize_ht
                )
                if result:
                    drawing_segments, char_boundaries = result
                    if drawing_segments:
                        use_path_based = True
                        print(f"  ✨ Using SVG path-based drawing ({len(drawing_segments)} segments, {len(char_boundaries)} chars)")
    
    # If path-based extraction failed, fall back to column-based
    if not use_path_based:
        print(f"  ⚠️  SVG path extraction failed, falling back to column-based drawing")
        # Fall back to existing column-based method
        draw_text_handwriting(
            variables, skip_rate, mode,
            eraser, eraser_mask_inv, eraser_ht, eraser_wd
        )
        return
    
    # Draw using path-based approach
    counter = 0
    current_char_idx = 0
    
    for seg_idx, segment in enumerate(drawing_segments):
        if len(segment) < 2:
            continue
            
        # Draw this path segment
        for i in range(len(segment) - 1):
            pt1 = segment[i]
            pt2 = segment[i + 1]
            
            # Clip coordinates to image bounds
            pt1 = (max(0, min(pt1[0], variables.resize_wd - 1)), 
                   max(0, min(pt1[1], variables.resize_ht - 1)))
            pt2 = (max(0, min(pt2[0], variables.resize_wd - 1)), 
                   max(0, min(pt2[1], variables.resize_ht - 1)))
            
            # Draw line on the canvas
            if mode == 'eraser':
                cv2.line(variables.drawn_frame, pt1, pt2, (255, 255, 255), 2)
            else:
                # Get color from original image at this location
                try:
                    color = variables.img[int(pt1[1]), int(pt1[0])].tolist()
                except:
                    color = [0, 0, 0]
                cv2.line(variables.drawn_frame, pt1, pt2, color, 2)
            
            # Hand position at current point
            hand_coord_x, hand_coord_y = pt2
            
            # Draw hand
            if mode == 'static':
                drawn_frame_with_hand = variables.drawn_frame.copy()
            elif mode == 'eraser' and eraser is not None:
                drawn_frame_with_hand = draw_eraser_on_img(
                    variables.drawn_frame.copy(),
                    eraser.copy(),
                    hand_coord_x,
                    hand_coord_y,
                    eraser_mask_inv,
                    eraser_ht,
                    eraser_wd,
                    variables.resize_ht,
                    variables.resize_wd,
                )
            else:
                drawn_frame_with_hand = draw_hand_on_img(
                    variables.drawn_frame.copy(),
                    variables.hand,
                    hand_coord_x,
                    hand_coord_y,
                    variables.hand_mask_inv,
                    variables.hand_ht,
                    variables.hand_wd,
                    variables.resize_ht,
                    variables.resize_wd,
                )
            
            counter += 1
            if counter % skip_rate == 0:
                if variables.watermark_path:
                    drawn_frame_with_hand = apply_watermark(
                        drawn_frame_with_hand,
                        variables.watermark_path,
                        variables.watermark_position,
                        variables.watermark_opacity,
                        variables.watermark_scale
                    )
                
                variables.video_object.write(drawn_frame_with_hand)
                variables.frames_written += 1
        
        # Check if we've finished a character and should pause
        if current_char_idx < len(char_boundaries) and seg_idx + 1 >= char_boundaries[current_char_idx]:
            # Finished a character
            if pause_after_char > 0:
                # Hold the current frame for pause
                for _ in range(pause_after_char):
                    if variables.watermark_path:
                        drawn_frame_with_hand = apply_watermark(
                            drawn_frame_with_hand,
                            variables.watermark_path,
                            variables.watermark_position,
                            variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(drawn_frame_with_hand)
                    variables.frames_written += 1
            
            current_char_idx += 1
    
    # Final reveal - overlay complete image
    # Only overlay where the current layer has content (non-white pixels)
    # This preserves previously drawn layers
    if mode != 'eraser':
        # Create a mask for pixels that belong to the current layer (non-white pixels)
        content_mask = np.any(variables.img < 250, axis=2)
        # Apply the colored image only where there is content
        variables.drawn_frame[content_mask] = variables.img[content_mask]


def extract_path_points(img_thresh, object_mask=None, sampling_rate=1):
    """
    Extract path points from drawing contours for point-by-point animation.
    
    Args:
        img_thresh: Thresholded grayscale image
        object_mask: Optional mask to limit extraction to specific region
        sampling_rate: Point sampling rate (1 = all points, 2 = every other point, etc.)
        
    Returns:
        List of (x, y) tuples representing the path points
    """
    # Apply mask if provided
    img_to_process = img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_to_process[object_mask_black_ind] = 255
    
    # Find contours in the image
    contours, _ = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE  # Get all points
    )
    
    # Extract all points from contours
    path_points = []
    for contour in contours:
        # Flatten contour array and extract points
        for point in contour:
            x, y = point[0]
            path_points.append((int(x), int(y)))
    
    # Sample points based on sampling_rate
    if sampling_rate > 1:
        path_points = path_points[::sampling_rate]
    
    # Sort points to create a drawing path (left to right, top to bottom)
    # Group by vertical bands (PATH_FOLLOW_VERTICAL_BAND_SIZE pixels each),
    # then sort horizontally within each band for natural drawing order
    path_points.sort(key=lambda p: (p[1] // PATH_FOLLOW_VERTICAL_BAND_SIZE, p[0]))
    
    return path_points


def compute_shape_interior_mask(img_thresh, img_shape, object_mask=None):
    """
    Compute a mask that identifies pixels inside closed shapes/paths.
    
    This function creates a binary mask where True indicates pixels that are
    inside closed contours, properly distinguishing between shape interiors
    and empty background regions.
    
    Args:
        img_thresh: Thresholded grayscale image with shape outlines
        img_shape: Shape of the target image (height, width)
        object_mask: Optional mask to limit detection to specific region
        
    Returns:
        Binary mask (boolean numpy array) where True = inside shape, False = outside/empty
    """
    # Apply object mask if provided
    img_to_process = img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_to_process[object_mask_black_ind] = 255
    
    # Find all contours in the image
    contours, hierarchy = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_CCOMP,  # Retrieve both external and internal (hole) contours
        cv2.CHAIN_APPROX_SIMPLE
    )
    
    # Create empty mask for shape interiors
    interior_mask = np.zeros(img_shape[:2], dtype=np.uint8)
    
    if len(contours) == 0:
        return interior_mask.astype(bool)
    
    # Fill each contour to create the interior mask
    # RETR_CCOMP gives us a two-level hierarchy:
    # - hierarchy[i][3] == -1: external contour (shape boundary)
    # - hierarchy[i][3] != -1: internal contour (hole in a shape)
    for i, contour in enumerate(contours):
        if hierarchy[0][i][3] == -1:  # External contour (shape boundary)
            # Fill this contour and all its children (handling holes properly)
            cv2.drawContours(interior_mask, [contour], 0, 255, -1)  # Fill shape
            
            # Now subtract any holes (child contours)
            child_idx = hierarchy[0][i][2]  # First child
            while child_idx != -1:
                cv2.drawContours(interior_mask, [contours[child_idx]], 0, 0, -1)  # Unfill hole
                child_idx = hierarchy[0][child_idx][0]  # Next sibling
    
    return interior_mask.astype(bool)


def apply_diagonal_fill_to_shape(variables, interior_mask, fill_pattern='diagonal', 
                                  skip_rate=5, black_pixel_threshold=10):
    """
    Apply diagonal (or other pattern) filling to pixels inside a shape mask.
    
    This function fills only the pixels marked as True in the interior_mask,
    using the specified pattern (diagonal, horizontal, or vertical).
    
    Args:
        variables: AllVariables object with image data
        interior_mask: Boolean mask indicating which pixels are inside shapes
        fill_pattern: Pattern for filling ('diagonal', 'horizontal', 'vertical', or None)
        skip_rate: Frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting content pixels
        
    Returns:
        None (modifies variables.drawn_frame in place)
    """
    if fill_pattern is None or fill_pattern == 'none':
        # No pattern filling - just copy all content
        content_mask = np.any(variables.img < SHAPE_FILL_CONTENT_THRESHOLD, axis=2) & interior_mask
        variables.drawn_frame[content_mask] = variables.img[content_mask]
        return
    
    # Validate pattern
    valid_patterns = ['diagonal', 'horizontal', 'vertical']
    if fill_pattern not in valid_patterns:
        print(f"  ⚠️ Invalid fill_pattern '{fill_pattern}', using 'diagonal' instead")
        fill_pattern = 'diagonal'
    
    # Find all content pixels that are also inside the shape
    img_thresh_copy = variables.img_thresh.copy()
    content_pixels = np.where((img_thresh_copy < black_pixel_threshold) & interior_mask)
    
    if len(content_pixels[0]) == 0:
        # No content to fill
        return
    
    print(f"  🎨 Filling shape interior with {fill_pattern} pattern: {len(content_pixels[0])} pixels")
    
    # Create pixel coordinate list
    pixel_coords = list(zip(content_pixels[0], content_pixels[1]))
    
    # Organize pixels by pattern (same logic as draw_coloriage)
    if fill_pattern == 'horizontal':
        # Group by horizontal rows
        horizontal_bands = {}
        for y, x in pixel_coords:
            if y not in horizontal_bands:
                horizontal_bands[y] = []
            horizontal_bands[y].append((y, x))
        
        sorted_rows = sorted(horizontal_bands.keys())
        bands = []
        for y_coord in sorted_rows:
            row_pixels = horizontal_bands[y_coord]
            row_pixels.sort(key=lambda p: p[1])
            bands.append(row_pixels)
            
    elif fill_pattern == 'vertical':
        # Group by vertical columns
        vertical_bands = {}
        for y, x in pixel_coords:
            if x not in vertical_bands:
                vertical_bands[x] = []
            vertical_bands[x].append((y, x))
        
        sorted_columns = sorted(vertical_bands.keys())
        bands = []
        for x_coord in sorted_columns:
            column_pixels = vertical_bands[x_coord]
            column_pixels.sort(key=lambda p: p[0])
            bands.append(column_pixels)
            
    else:  # diagonal (default)
        # Group by diagonal bands (zigzag pattern)
        diagonal_bands = {}
        for y, x in pixel_coords:
            diagonal_index = y + x
            if diagonal_index not in diagonal_bands:
                diagonal_bands[diagonal_index] = []
            diagonal_bands[diagonal_index].append((y, x))
        
        sorted_diagonals = sorted(diagonal_bands.keys())
        bands = []
        for i, diag_idx in enumerate(sorted_diagonals):
            diagonal_pixels = diagonal_bands[diag_idx]
            # Zigzag: alternate between ascending and descending
            if i % 2 == 0:
                diagonal_pixels.sort(key=lambda p: p[0])
            else:
                diagonal_pixels.sort(key=lambda p: p[0], reverse=True)
            bands.append(diagonal_pixels)
    
    print(f"  📊 Organized into {len(bands)} bands")
    
    # Apply filling with animation
    counter = 0
    
    for band_idx, band in enumerate(bands):
        band_size = len(band)
        segment_size = max(SHAPE_FILL_SEGMENT_SIZE, band_size // SHAPE_FILL_SEGMENTS_PER_BAND)
        
        for segment_start in range(0, band_size, segment_size):
            segment_end = min(segment_start + segment_size, band_size)
            segment = band[segment_start:segment_end]
            
            if segment:
                # Vectorized pixel coloring
                segment_array = np.array(segment)
                y_coords = segment_array[:, 0]
                x_coords = segment_array[:, 1]
                
                # Copy colors from source to drawn frame
                variables.drawn_frame[y_coords, x_coords] = variables.img[y_coords, x_coords]
                
                # Place hand at middle of segment
                mid_idx = len(segment) // 2
                hand_coord_y, hand_coord_x = segment[mid_idx]
                
                # Draw hand
                drawn_frame_with_hand = draw_hand_on_img(
                    variables.drawn_frame.copy(),
                    variables.hand,
                    hand_coord_x,
                    hand_coord_y,
                    variables.hand_mask_inv,
                    variables.hand_ht,
                    variables.hand_wd,
                    variables.resize_ht,
                    variables.resize_wd,
                )
                
                counter += 1
                adjusted_skip_rate = max(1, skip_rate // 2)
                is_last_segment = (band_idx == len(bands) - 1) and (segment_end >= band_size)
                
                if counter % adjusted_skip_rate == 0 or is_last_segment:
                    if variables.watermark_path:
                        drawn_frame_with_hand = apply_watermark(
                            drawn_frame_with_hand,
                            variables.watermark_path,
                            variables.watermark_position,
                            variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    
                    variables.video_object.write(drawn_frame_with_hand)
                    variables.frames_written += 1
    
    print(f"  ✅ Shape interior filling complete")


def draw_path_follow(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10,
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    jitter_amount=PATH_FOLLOW_DEFAULT_JITTER, 
    speed_variation=PATH_FOLLOW_DEFAULT_SPEED_VARIATION, 
    point_sampling=PATH_FOLLOW_DEFAULT_SAMPLING,
    path_config=None,
    fill_pattern=None
):
    """
    Draw animation following path points sequentially with natural hand movement.
    
    This implements a point-by-point path following animation where the hand/object 
    moves from one path point to the next, simulating real hand drawing.
    
    Args:
        variables: AllVariables object with image data
        object_mask: Optional mask to limit drawing to specific region
        skip_rate: Base frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting drawn pixels
        eraser: Eraser image (for eraser mode)
        eraser_mask_inv: Inverted eraser mask (for eraser mode)
        eraser_ht, eraser_wd: Eraser dimensions
        jitter_amount: Amount of random offset for natural hand movement (pixels)
        speed_variation: Variation in drawing speed (0-1, where 0.2 = 20% variation)
        point_sampling: Sample every Nth point (1=all points, 2=every other point, etc.)
        path_config: Optional[Union[dict, list]] with predefined path points
            (e.g. {"points": [{"x": 12, "y": 30}, ...]} or [{"x": 12, "y": 30}, ...])
        fill_pattern: Optional pattern for filling shape interiors ('diagonal', 'horizontal', 
            'vertical', or None). If None, uses simple content masking without pattern animation.
    """
    # Check if we have predefined path points from config
    pen_up_markers = set()  # Track indices where pen should be lifted (path breaks)
    if path_config:
        # Support both formats: array directly or object with 'points' key
        try:
            if isinstance(path_config, list):
                # Direct array format: [{"x": 1, "y": 2}, ...]
                print(f"  🎨 Path follow mode: using predefined path points from config (array format)...")
                path_points = []
                for i, p in enumerate(path_config):
                    path_points.append((p['x'], p['y']))
                    # Check for pen_up marker to detect path breaks
                    if p.get('pen_up', False):
                        pen_up_markers.add(i)
                print(f"  📍 Using {len(path_points)} predefined path points")
                if pen_up_markers:
                    print(f"  ✂️  Detected {len(pen_up_markers)} path breaks (pen lifts)")
            elif isinstance(path_config, dict) and 'points' in path_config:
                # Object format: {"points": [{"x": 1, "y": 2}, ...]}
                print(f"  🎨 Path follow mode: using predefined path points from config (object format)...")
                path_points = []
                for i, p in enumerate(path_config['points']):
                    path_points.append((p['x'], p['y']))
                    # Check for pen_up marker to detect path breaks
                    if p.get('pen_up', False):
                        pen_up_markers.add(i)
                print(f"  📍 Using {len(path_points)} predefined path points")
                if pen_up_markers:
                    print(f"  ✂️  Detected {len(pen_up_markers)} path breaks (pen lifts)")
            else:
                # Invalid format, fall through to image extraction
                print(f"  ⚠️ Invalid path_config format (received {type(path_config).__name__}), falling back to image extraction")
                path_config = None
        except (KeyError, TypeError):
            # Malformed point data (missing 'x' or 'y' keys, or wrong type)
            print(f"  ⚠️ Malformed path_config data - each point must have 'x' and 'y' coordinates, falling back to image extraction")
            path_config = None
    
    if not path_config:
        print(f"  🎨 Path follow mode: extracting path points from image...")
        pen_up_markers = set()  # No path breaks when extracting from image
        
        # Extract path points from the drawing
        path_points = extract_path_points(
            variables.img_thresh, 
            object_mask, 
            sampling_rate=point_sampling
        )
        
        if len(path_points) == 0:
            print("  ⚠️ No path points found")
            return
        
        print(f"  📍 Found {len(path_points)} path points to follow")
    
    # Initialize animation data if JSON export is enabled
    if variables.export_json:
        variables.animation_data = {
            "drawing_sequence": [],
            "frames_written": [],
            "path_points": [[int(p[0]), int(p[1])] for p in path_points]
        }
    
    # For each path point, draw progressively and move hand
    counter = 0
    drawn_points = set()  # Track which points we've already drawn
    prev_point = None  # Track previous point for line drawing
    
    # Reuse a single line mask buffer for efficiency (avoid repeated allocation)
    # Note: We use full image size rather than bounding boxes for simplicity and
    # because line_mask.fill(0) is very fast (O(n) memset) and the mask is reused
    line_mask = np.zeros_like(variables.img_thresh)
    
    for idx, (px, py) in enumerate(path_points):
        # Skip if already drawn
        if (px, py) in drawn_points:
            continue
        
        # Check if we should lift the pen before this point (path break)
        # This happens when:
        # 1. prev_point is None (first point or after a previous pen lift)
        # 2. Current point has a pen_up marker (from SVG path discontinuity)
        should_lift_pen = (prev_point is None) or (idx in pen_up_markers)
        
        # Draw continuous line from previous point to current point (not dotted)
        # But only if pen was not lifted (no path break)
        if prev_point is not None and not should_lift_pen:
            # Draw a line between previous point and current point using cv2.line
            # This creates smooth continuous lines instead of dotted points
            prev_px, prev_py = prev_point
            
            # Clear and reuse the line mask buffer
            line_mask.fill(0)
            cv2.line(line_mask, (prev_px, prev_py), (px, py), 255, thickness=PATH_FOLLOW_DRAW_RADIUS * 2)
            
            # Find all pixels along the line and filter by content using vectorized operations
            line_pixels_y, line_pixels_x = np.where(line_mask > 0)
            
            # Create masks for bounds checking and content detection (vectorized)
            in_bounds = ((line_pixels_x >= 0) & (line_pixels_x < variables.resize_wd) & 
                        (line_pixels_y >= 0) & (line_pixels_y < variables.resize_ht))
            
            # Get valid coordinates
            valid_y = line_pixels_y[in_bounds]
            valid_x = line_pixels_x[in_bounds]
            
            # Check which pixels are part of the drawing (vectorized)
            is_content = variables.img_thresh[valid_y, valid_x] < PATH_FOLLOW_PIXEL_THRESHOLD
            
            # ✅ FIX: Convert to int32 BEFORE using as indices
            content_y = valid_y[is_content].astype(np.int32)
            content_x = valid_x[is_content].astype(np.int32)
            
            # Draw all valid content pixels using vectorized assignment (faster & safer)
            if len(content_y) > 0:
                variables.drawn_frame[content_y, content_x] = variables.img[content_y, content_x]
                # Add to drawn_points set
                for lx, ly in zip(content_x, content_y):
                    drawn_points.add((int(lx), int(ly)))
        else:
            # For the first point, draw a small circle around it (vectorized)
            y_range = np.arange(max(0, py - PATH_FOLLOW_DRAW_RADIUS), 
                               min(variables.resize_ht, py + PATH_FOLLOW_DRAW_RADIUS + 1))
            x_range = np.arange(max(0, px - PATH_FOLLOW_DRAW_RADIUS), 
                               min(variables.resize_wd, px + PATH_FOLLOW_DRAW_RADIUS + 1))
            
            # Create coordinate grids
            yy, xx = np.meshgrid(y_range, x_range, indexing='ij')
            
            # Check which pixels are content
            is_content = variables.img_thresh[yy, xx] < PATH_FOLLOW_PIXEL_THRESHOLD
            
            # ✅ FIX: Convert to int32 BEFORE using as indices
            content_y = yy[is_content].astype(np.int32)
            content_x = xx[is_content].astype(np.int32)
            
            # Draw content pixels using vectorized assignment (faster & safer)
            if len(content_y) > 0:
                variables.drawn_frame[content_y, content_x] = variables.img[content_y, content_x]
                # Add to drawn_points set
                for lx, ly in zip(content_x, content_y):
                    drawn_points.add((int(lx), int(ly)))
        
        # Progressive reveal: Show the shape fill progressively as we trace the outline
        # This ensures filled shapes become visible during animation, not just at the end
        # Apply progressive reveal based on path progress (every 10 points for performance)
        should_reveal = (idx % 10 == 0) or (idx == len(path_points) - 1)
        if should_reveal:
            progress = (idx + 1) / len(path_points)
            # Start revealing at 30% progress, fully visible by 100%
            if progress >= 0.3:
                # Calculate opacity for fade-in effect
                fade_progress = min(1.0, (progress - 0.3) / 0.7)  # 0.0 at 30%, 1.0 at 100%
                # Create a mask for all shape content (including fill)
                content_mask = np.any(variables.img < PATH_FOLLOW_PIXEL_THRESHOLD, axis=2)
                
                # For better performance and visual quality, apply content directly with opacity
                # This approach is simpler and avoids blending artifacts
                if fade_progress >= 0.95:
                    # Nearly/fully visible - direct copy for best quality
                    variables.drawn_frame[content_mask] = variables.img[content_mask]
                else:
                    # Partial visibility - apply with fade-in effect
                    # Extract pixels that need blending (optimize by doing this once)
                    content_pixels = variables.img[content_mask]
                    current_pixels = variables.drawn_frame[content_mask]
                    # Use vectorized blending with integer arithmetic for better performance
                    # Blend: current * (1 - alpha) + content * alpha
                    # Use integer math with scaling to avoid float conversion overhead
                    alpha_scaled = int(fade_progress * 256)
                    blended = ((current_pixels.astype(np.int32) * (256 - alpha_scaled) + 
                               content_pixels.astype(np.int32) * alpha_scaled) >> 8).astype(np.uint8)
                    variables.drawn_frame[content_mask] = blended
        
        # Update previous point for next iteration
        # This must be done after drawing the path content (lines 414-501)
        # but before hand positioning for this frame
        # IMPORTANT: If current point has pen_up marker, reset prev_point to None
        # This prevents drawing a line FROM this lifted point TO the next point
        if idx in pen_up_markers:
            prev_point = None  # Lift pen - next point starts a new segment
        else:
            prev_point = (px, py)  # Continue from this point
        
        # Add natural hand jitter
        jitter_x = (np.random.random() - 0.5) * 2 * jitter_amount
        jitter_y = (np.random.random() - 0.5) * 2 * jitter_amount
        hand_coord_x = int(px + jitter_x)
        hand_coord_y = int(py + jitter_y)
        
        # Clamp to image bounds
        hand_coord_x = max(0, min(hand_coord_x, variables.resize_wd - 1))
        hand_coord_y = max(0, min(hand_coord_y, variables.resize_ht - 1))
        
        # Draw hand on frame
        drawn_frame_with_hand = draw_hand_on_img(
            variables.drawn_frame.copy(),
            variables.hand,
            hand_coord_x,
            hand_coord_y,
            variables.hand_mask_inv,
            variables.hand_ht,
            variables.hand_wd,
            variables.resize_ht,
            variables.resize_wd,
        )
        
        counter += 1
        
        # Vary speed naturally but with reduced skip rate for more realistic hand movement
        speed_factor = 1.0 + (np.random.random() - 0.5) * 2 * speed_variation
        # Reduce skip_rate effect by dividing by 2 for smoother animation (more frames)
        base_skip_rate = max(1, skip_rate // 2)
        adjusted_skip_rate = max(1, int(base_skip_rate * speed_factor))
        
        # Write frame based on adjusted skip rate
        if counter % adjusted_skip_rate == 0 or idx == len(path_points) - 1:
            # Apply watermark if specified
            if variables.watermark_path:
                drawn_frame_with_hand = apply_watermark(
                    drawn_frame_with_hand,
                    variables.watermark_path,
                    variables.watermark_position,
                    variables.watermark_opacity,
                    variables.watermark_scale
                )
            
            variables.video_object.write(drawn_frame_with_hand)
            variables.frames_written += 1
            
            # Capture animation data if JSON export is enabled
            if variables.export_json:
                frame_data = {
                    "frame_number": len(variables.animation_data["frames_written"]),
                    "path_point_index": int(idx),
                    "path_point": {"x": int(px), "y": int(py)},
                    "hand_position": {
                        "x": int(hand_coord_x),
                        "y": int(hand_coord_y),
                        "jitter": {"x": float(jitter_x), "y": float(jitter_y)}
                    },
                    "speed_factor": float(speed_factor),
                    "points_remaining": int(len(path_points) - idx - 1)
                }
                variables.animation_data["frames_written"].append(frame_data)
        
        # Progress indicator
        if idx > 0 and idx % PATH_FOLLOW_PROGRESS_INTERVAL == 0:
            progress = (idx / len(path_points)) * 100
            print(f"  Path follow: {progress:.1f}% ({idx}/{len(path_points)} points)")
    
    # After drawing all points, fill shape interiors with proper masking
    # Compute which pixels are truly inside closed shapes (not just any non-white pixel)
    print(f"  🎨 Computing shape interior mask for proper filling...")
    interior_mask = compute_shape_interior_mask(
        variables.img_thresh,
        variables.img.shape,
        object_mask
    )
    
    # Apply filling based on the fill_pattern parameter
    if fill_pattern is not None and fill_pattern != 'none':
        # Use pattern-based filling (diagonal, horizontal, or vertical)
        apply_diagonal_fill_to_shape(
            variables, 
            interior_mask, 
            fill_pattern=fill_pattern,
            skip_rate=skip_rate,
            black_pixel_threshold=black_pixel_threshold
        )
    else:
        # Simple filling: just copy content inside the shape mask
        content_mask = np.any(variables.img < SHAPE_FILL_CONTENT_THRESHOLD, axis=2) & interior_mask
        variables.drawn_frame[content_mask] = variables.img[content_mask]
    
    # Write multiple final frames WITHOUT hand to show completed drawing
    # This ensures the hand disappears and the complete result is visible for sufficient time
    # Writing 10 frames provides approximately 0.33 seconds at 30fps or 0.2 seconds at 50fps
    final_frame_without_hand = variables.drawn_frame.copy()
    
    # Apply watermark if specified
    if variables.watermark_path:
        final_frame_without_hand = apply_watermark(
            final_frame_without_hand,
            variables.watermark_path,
            variables.watermark_position,
            variables.watermark_opacity,
            variables.watermark_scale
        )
    
    # Write multiple final frames to ensure completion is visible
    NUM_FINAL_FRAMES = 10  # Hold final result for ~0.33s at 30fps
    for _ in range(NUM_FINAL_FRAMES):
        variables.video_object.write(final_frame_without_hand)
        variables.frames_written += 1
    
    print(f"  ✅ Path follow complete: {len(path_points)} points traced, {NUM_FINAL_FRAMES} final frames written")


def draw_path_follow_then_color(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10,
    jitter_amount=PATH_FOLLOW_DEFAULT_JITTER, 
    speed_variation=PATH_FOLLOW_DEFAULT_SPEED_VARIATION, 
    point_sampling=PATH_FOLLOW_DEFAULT_SAMPLING,
    coloriage_pattern='diagonal',
    path_config=None
):
    """
    Autonomous path follow with automatic coloring.
    
    Phase 1: Draw outlines by following contours/paths (like path_follow mode)
    Phase 2: Automatically fill colors using coloriage mode if image has colors
    
    This creates a two-phase animation:
    1. Fine line drawing of outlines (cool effect)
    2. Progressive coloring of filled regions
    
    Args:
        variables: AllVariables object with image data
        object_mask: Optional mask to limit drawing to specific region
        skip_rate: Base frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting drawn pixels
        jitter_amount: Amount of random offset for natural hand movement (pixels)
        speed_variation: Variation in drawing speed (0-1, where 0.2 = 20% variation)
        point_sampling: Sample every Nth point (1=all points, 2=every other point, etc.)
        coloriage_pattern: Pattern for coloring phase ('diagonal' or 'horizontal')
        path_config: Optional dict with predefined path points
    """
    print(f"  🎨 Autonomous path follow with auto-coloring...")
    
    # Phase 1: Draw outlines using path_follow
    print(f"  📝 Phase 1: Drawing outlines...")
    
    # Save the current drawn_frame state before path follow
    frame_before_path = variables.drawn_frame.copy()
    
    # Execute path follow to draw outlines
    draw_path_follow(
        variables=variables,
        object_mask=object_mask,
        skip_rate=skip_rate,
        black_pixel_threshold=black_pixel_threshold,
        eraser=None,
        eraser_mask_inv=None,
        eraser_ht=0,
        eraser_wd=0,
        jitter_amount=jitter_amount,
        speed_variation=speed_variation,
        point_sampling=point_sampling,
        path_config=path_config
    )
    
    print(f"  ✅ Phase 1 complete: Outlines drawn")
    
    # Phase 2: Check if image has colors and fill them
    print(f"  🎨 Phase 2: Checking for colors to fill...")
    
    # Check if the image has color (not just grayscale outlines)
    # Look for pixels that differ between color channels
    img_to_check = variables.img
    if object_mask is not None:
        # Apply mask
        img_to_check = variables.img.copy()
        object_mask_black_ind = np.where(object_mask == 0)
        img_to_check[object_mask_black_ind] = 255
    
    # Check if there are colored pixels (channels differ)
    b_channel = img_to_check[:, :, 0]
    g_channel = img_to_check[:, :, 1]
    r_channel = img_to_check[:, :, 2]
    
    # Find pixels where channels differ significantly (colored, not grayscale)
    color_diff_rg = np.abs(r_channel.astype(int) - g_channel.astype(int))
    color_diff_rb = np.abs(r_channel.astype(int) - b_channel.astype(int))
    color_diff_gb = np.abs(g_channel.astype(int) - b_channel.astype(int))
    
    has_color = np.any((color_diff_rg > 10) | (color_diff_rb > 10) | (color_diff_gb > 10))
    
    if has_color:
        print(f"  🎨 Colors detected! Starting progressive coloring...")
        
        # Use coloriage to fill in the colors
        draw_coloriage(
            variables=variables,
            object_mask=object_mask,
            skip_rate=skip_rate,
            black_pixel_threshold=black_pixel_threshold,
            coloriage_pattern=coloriage_pattern
        )
        
        print(f"  ✅ Phase 2 complete: Colors filled")
    else:
        print(f"  ℹ️  No colors detected, skipping coloring phase")
    
    print(f"  ✅ Autonomous path follow with auto-coloring complete")