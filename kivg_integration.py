
"""
Kivg Integration Module for Griboo Engine
==========================================

This module integrates the kivg plugin's SVG line animation capabilities
into the griboo-engine system as a 'kivg_draw' animation mode.

Features:
- Progressive SVG path drawing animation using kivg's rendering
- Support for both sequential and parallel path animation
- Hand overlay with two rendering modes:
  * 'griboo': Uses griboo-engine's existing hand drawing method (default)
  * 'kivg': Uses kivg's native HandOverlay for a more authentic effect
- Customizable hand image, scale, and offset
- Frame-by-frame export for video generation
- Integration with griboo-engine's layer system

Usage:
    In JSON configuration:
    {
        "layers": [
            {
                "type": "kivg",
                "svg_path": "path/to/your.svg",
                "mode": "kivg_draw",
                "fill": true,
                "animate": true,
                "anim_type": "seq",
                "line_width": 2,
                "line_color": [0, 0, 0, 255],
                "fps": 30,
                "duration": 2.0,
                "hand_draw": true,
                "hand_render_mode": "kivg",
                "hand_scale": 0.30,
                "hand_offset": [-18, -140]
            }
        ]
    }

Hand Rendering Modes:
    - 'griboo' (default): Uses griboo-engine's hand overlay method.
      Provides consistency with other griboo-engine animations.
      Works with custom layer sizes and positions.
    
    - 'kivg': Uses kivg's native HandOverlay class.
      Provides a more authentic whiteboard-style drawing effect.
      Best for full-canvas animations without custom positioning.
      Supports custom hand images via the 'hand_image' option.
"""

import os
import sys
import numpy as np
import cv2
from typing import List, Dict, Any, Optional, Tuple, Union

# Add plugins directory to path for kivg import
plugins_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plugins')
if plugins_dir not in sys.path:
    sys.path.insert(0, plugins_dir)

# Import kivg module and HandOverlay
KIVG_AVAILABLE = False
KIVG_HAND_OVERLAY_AVAILABLE = False
Kivg = None  # Will be set if available
HandOverlay = None  # Will be set if available

def _import_kivg_modules():
    """Import kivg modules and set availability flags."""
    global KIVG_AVAILABLE, KIVG_HAND_OVERLAY_AVAILABLE, Kivg, HandOverlay
    
    try:
        from kivg import Kivg as KivgClass
        Kivg = KivgClass
        KIVG_AVAILABLE = True
    except ImportError:
        print("⚠️ Warning: kivg module not available. Kivg draw features disabled.")
        return
    
    try:
        from kivg.rendering.hand_overlay import HandOverlay as HO
        HandOverlay = HO
        KIVG_HAND_OVERLAY_AVAILABLE = True
    except ImportError:
        print("⚠️ Warning: kivg HandOverlay not available. Using fallback hand rendering.")

_import_kivg_modules()

# Hand positioning constants for kivg layer drawing
# These offsets align the pen tip of the hand image with the drawing position
HAND_OFFSET_X_RATIO = 0.3  # Move hand left (ratio of hand width)
HAND_OFFSET_Y_RATIO = 0.9  # Move hand up (ratio of hand height)


def _alpha_blend_region(
    src_region: np.ndarray,
    dst_region: np.ndarray
) -> np.ndarray:
    """
    Alpha blend a source BGRA region onto a destination BGR region.
    
    Args:
        src_region: Source region with 4 channels (BGRA)
        dst_region: Destination region with 3 channels (BGR)
        
    Returns:
        Blended BGR region
    """
    alpha = src_region[:, :, 3:4].astype(float) / 255.0
    src_rgb = src_region[:, :, :3]
    blended = (src_rgb * alpha + dst_region * (1 - alpha)).astype(np.uint8)
    return blended


def is_kivg_available() -> bool:
    """Check if kivg module is available."""
    return KIVG_AVAILABLE


def parse_color_to_rgba(color: Union[str, List, Tuple]) -> Tuple[int, int, int, int]:
    """
    Parse color from various formats to RGBA (0-255).
    
    Args:
        color: Color in hex string, RGB list/tuple, or RGBA list/tuple
        
    Returns:
        Tuple of (R, G, B, A) in 0-255 range
    """
    if isinstance(color, str):
        if color.startswith('#'):
            hex_color = color.lstrip('#')
            if len(hex_color) == 6:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                return (r, g, b, 255)
            elif len(hex_color) == 8:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                a = int(hex_color[6:8], 16)
                return (r, g, b, a)
        # Named colors
        color_map = {
            'black': (0, 0, 0, 255),
            'white': (255, 255, 255, 255),
            'red': (255, 0, 0, 255),
            'green': (0, 255, 0, 255),
            'blue': (0, 0, 255, 255),
            'yellow': (255, 255, 0, 255),
            'transparent': (0, 0, 0, 0)
        }
        return color_map.get(color.lower(), (0, 0, 0, 255))
    
    if isinstance(color, (list, tuple)):
        if len(color) == 3:
            return (int(color[0]), int(color[1]), int(color[2]), 255)
        elif len(color) == 4:
            return (int(color[0]), int(color[1]), int(color[2]), int(color[3]))
    
    return (0, 0, 0, 255)


def parse_color_to_bgr(color: Union[str, List, Tuple]) -> Tuple[int, int, int]:
    """
    Parse color from various formats to BGR (for OpenCV).
    
    Args:
        color: Color in hex string, RGB list/tuple, or RGBA list/tuple
        
    Returns:
        Tuple of (B, G, R) in 0-255 range
    """
    rgba = parse_color_to_rgba(color)
    return (rgba[2], rgba[1], rgba[0])


def generate_kivg_frames_with_positions(
    svg_path: str,
    width: int,
    height: int,
    background: Tuple[int, int, int, int] = (255, 255, 255, 255),
    fill: bool = True,
    animate: bool = True,
    anim_type: str = "seq",
    line_width: int = 2,
    line_color: Tuple[int, int, int, int] = (0, 0, 0, 255),
    fps: int = 30,
    duration: Optional[float] = None
) -> Tuple[List[np.ndarray], List[Tuple[int, int]]]:
    """
    Generate animation frames for an SVG using kivg WITHOUT hand overlay.
    Also returns the drawing positions for each frame.
    
    This allows griboo-engine to add its own hand overlay using the 
    existing draw_hand_on_img function for consistent hand positioning.
    
    Args:
        svg_path: Path to the SVG file
        width: Output frame width
        height: Output frame height
        background: RGBA background color (0-255)
        fill: Whether to fill shapes after drawing
        animate: Whether to animate the drawing
        anim_type: Animation type ("seq" or "par")
        line_width: Width of drawn lines
        line_color: RGBA color for lines (0-255)
        fps: Frames per second for animation
        duration: Optional duration in seconds
        
    Returns:
        Tuple of (frames, positions):
            - frames: List of BGR numpy arrays (without hand)
            - positions: List of (x, y) tuples for hand positioning
    """
    if not KIVG_AVAILABLE or Kivg is None:
        print("❌ Kivg not available, cannot generate frames")
        return [], []
    
    if not os.path.exists(svg_path):
        print(f"❌ SVG file not found: {svg_path}")
        return [], []
    
    # Create kivg renderer
    kivg = Kivg(width=width, height=height, background=background)
    
    # Calculate duration based on animation step if not specified
    if duration is not None:
        dur = duration / fps if fps > 0 else 0.02
    else:
        dur = 0.02  # Default duration per step
    
    # Draw the SVG with animation - WITHOUT hand (hand_draw=False)
    # We'll add the hand separately using griboo-engine's method
    frames = kivg.draw(
        svg_path,
        animate=animate,
        anim_type=anim_type,
        fill=fill,
        line_width=line_width,
        line_color=line_color,
        dur=dur,
        fps=fps,
        hand_draw=False  # Don't use kivg's hand, we'll use griboo-engine's
    )
    
    if frames is None:
        # Static drawing, get single frame
        frames = [kivg.get_image()]
    
    # Convert RGBA frames to BGRA for OpenCV (preserving alpha for compositing)
    bgr_frames = []
    for frame in frames:
        if frame is not None and len(frame.shape) == 3:
            if frame.shape[2] == 4:
                # RGBA to BGRA - keep alpha channel for compositing
                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGRA)
            else:
                bgr_frame = frame.copy()
            bgr_frames.append(bgr_frame)
    
    # Get the ACTUAL drawing positions from kivg (synchronized with animation)
    positions = kivg.get_drawing_positions()
    
    print(f"  🔍 DEBUG: Got {len(positions)} actual drawing positions from kivg")
    if positions and len(positions) > 0:
        for i in range(min(5, len(positions))):
            print(f"  🔍 Frame {i}: pos={positions[i]}")
    
    # Ensure we have positions for all frames (fallback if needed)
    if len(positions) < len(bgr_frames):
        print(f"  ⚠️ Position count mismatch: {len(positions)} positions vs {len(bgr_frames)} frames")
        # Pad with center position
        center_pos = (width // 2, height // 2)
        while len(positions) < len(bgr_frames):
            positions.append(center_pos)
    
    return bgr_frames, positions


def generate_kivg_frames(
    svg_path: str,
    width: int,
    height: int,
    background: Tuple[int, int, int, int] = (255, 255, 255, 255),
    fill: bool = True,
    animate: bool = True,
    anim_type: str = "seq",
    line_width: int = 2,
    line_color: Tuple[int, int, int, int] = (0, 0, 0, 255),
    fps: int = 30,
    duration: Optional[float] = None,
    hand_draw: bool = False,
    hand_image: Optional[str] = None,
    hand_scale: float = 0.30,
    hand_offset: Tuple[int, int] = (-15, -140)
) -> List[np.ndarray]:
    """
    Generate animation frames for an SVG using kivg.
    
    NOTE: For integration with griboo-engine, it's recommended to use
    generate_kivg_frames_with_positions() instead, which returns positions
    that can be used with griboo-engine's draw_hand_on_img function.
    
    Args:
        svg_path: Path to the SVG file
        width: Output frame width
        height: Output frame height
        background: RGBA background color (0-255)
        fill: Whether to fill shapes after drawing
        animate: Whether to animate the drawing
        anim_type: Animation type ("seq" or "par")
        line_width: Width of drawn lines
        line_color: RGBA color for lines (0-255)
        fps: Frames per second for animation
        duration: Optional duration in seconds (overrides kivg's default)
        hand_draw: Whether to show hand during drawing (uses kivg's hand)
        hand_image: Path to custom hand image
        hand_scale: Scale factor for hand image
        hand_offset: Offset (x, y) for hand position
        
    Returns:
        List of BGR numpy arrays representing animation frames
    """
    if not KIVG_AVAILABLE or Kivg is None:
        print("❌ Kivg not available, cannot generate frames")
        return []
    
    if not os.path.exists(svg_path):
        print(f"❌ SVG file not found: {svg_path}")
        return []
    
    # Create kivg renderer
    kivg = Kivg(width=width, height=height, background=background)
    
    # Calculate duration based on animation step if not specified
    if duration is not None:
        dur = duration / fps if fps > 0 else 0.02
    else:
        dur = 0.02  # Default duration per step
    
    # Draw the SVG with animation
    frames = kivg.draw(
        svg_path,
        animate=animate,
        anim_type=anim_type,
        fill=fill,
        line_width=line_width,
        line_color=line_color,
        dur=dur,
        fps=fps,
        hand_draw=hand_draw,
        hand_image=hand_image,
        hand_scale=hand_scale,
        hand_offset=hand_offset
    )
    
    if frames is None:
        # Static drawing, get single frame
        frames = [kivg.get_image()]
    
    # Convert RGBA frames to BGRA for OpenCV (preserving alpha for compositing)
    bgr_frames = []
    for frame in frames:
        if frame is not None and len(frame.shape) == 3:
            if frame.shape[2] == 4:
                # RGBA to BGRA - keep alpha channel for compositing
                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGRA)
            else:
                bgr_frame = frame.copy()
            bgr_frames.append(bgr_frame)
    
    return bgr_frames


def generate_kivg_frames_with_hand_overlay(
    svg_path: str,
    width: int,
    height: int,
    background: Tuple[int, int, int, int] = (255, 255, 255, 255),
    fill: bool = True,
    animate: bool = True,
    anim_type: str = "seq",
    line_width: int = 2,
    line_color: Tuple[int, int, int, int] = (0, 0, 0, 255),
    fps: int = 30,
    duration: Optional[float] = None,
    hand_image: Optional[str] = None,
    hand_scale: float = 0.30,
    hand_offset: Tuple[int, int] = (-18, -140)
) -> List[np.ndarray]:
    """
    Generate animation frames for an SVG using kivg with native HandOverlay.
    
    This function uses kivg's built-in HandOverlay for a more authentic
    whiteboard-style drawing animation. The hand image follows the stroke
    being drawn and provides a seamless drawing effect.
    
    Args:
        svg_path: Path to the SVG file
        width: Output frame width
        height: Output frame height
        background: RGBA background color (0-255)
        fill: Whether to fill shapes after drawing
        animate: Whether to animate the drawing
        anim_type: Animation type ("seq" or "par")
        line_width: Width of drawn lines
        line_color: RGBA color for lines (0-255)
        fps: Frames per second for animation
        duration: Optional duration in seconds
        hand_image: Path to custom hand image (uses default if None)
        hand_scale: Scale factor for hand image (0.0-1.0, default 0.30)
        hand_offset: Offset (x, y) from drawing point for hand positioning
        
    Returns:
        List of BGRA numpy arrays representing animation frames with hand overlay
    """
    if not KIVG_AVAILABLE or Kivg is None:
        print("❌ Kivg not available, cannot generate frames")
        return []
    
    if not os.path.exists(svg_path):
        print(f"❌ SVG file not found: {svg_path}")
        return []
    
    # Create kivg renderer
    kivg = Kivg(width=width, height=height, background=background)
    
    # Calculate duration based on animation step if not specified
    if duration is not None:
        dur = duration / fps if fps > 0 else 0.02
    else:
        dur = 0.02  # Default duration per step
    
    # Draw the SVG with animation using kivg's native hand_draw feature
    frames = kivg.draw(
        svg_path,
        animate=animate,
        anim_type=anim_type,
        fill=fill,
        line_width=line_width,
        line_color=line_color,
        dur=dur,
        fps=fps,
        hand_draw=True,  # Use kivg's native hand rendering
        hand_image=hand_image,
        hand_scale=hand_scale,
        hand_offset=hand_offset
    )
    
    if frames is None:
        # Static drawing, get single frame
        frames = [kivg.get_image()]
    
    # Convert RGBA frames to BGRA for OpenCV
    bgr_frames = []
    for frame in frames:
        if frame is not None and len(frame.shape) == 3:
            if frame.shape[2] == 4:
                # RGBA to BGRA for OpenCV compatibility
                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGRA)
            else:
                bgr_frame = frame.copy()
            bgr_frames.append(bgr_frame)
    
    return bgr_frames


def create_hand_overlay(
    hand_image_path: Optional[str] = None,
    hand_scale: float = 0.30,
    hand_offset: Tuple[int, int] = (-18, -140)
) -> Optional[Any]:
    """
    Create a HandOverlay instance for use with kivg animations.
    
    This function provides a convenient way to create a HandOverlay
    that can be used to overlay a drawing hand on animation frames.
    
    Args:
        hand_image_path: Path to custom hand image (uses default if None)
        hand_scale: Scale factor for hand image (0.0-1.0, default 0.30)
        hand_offset: Offset (x, y) from drawing point for hand positioning
        
    Returns:
        HandOverlay instance if available and creation succeeds, None otherwise
    """
    if not KIVG_HAND_OVERLAY_AVAILABLE or HandOverlay is None:
        return None
    
    try:
        return HandOverlay(
            hand_image_path=hand_image_path,
            scale=hand_scale,
            offset=hand_offset
        )
    except Exception as e:
        print(f"  ⚠️ Failed to create HandOverlay: {e}")
        return None


def overlay_hand_on_frame(
    frame: np.ndarray,
    x: int,
    y: int,
    hand_overlay: Optional[Any] = None,
    hand_image_path: Optional[str] = None,
    hand_scale: float = 0.30,
    hand_offset: Tuple[int, int] = (-18, -140)
) -> np.ndarray:
    """
    Overlay a drawing hand on a single frame using kivg's HandOverlay.
    
    This function can be used to add hand overlay to individual frames,
    useful for custom animation workflows or post-processing.
    
    Args:
        frame: The frame image (RGBA or BGR numpy array)
        x: X coordinate of the drawing point
        y: Y coordinate of the drawing point
        hand_overlay: Existing HandOverlay instance (creates new one if None)
        hand_image_path: Path to custom hand image (used if hand_overlay is None)
        hand_scale: Scale factor for hand image (used if hand_overlay is None)
        hand_offset: Offset (x, y) from drawing point (used if hand_overlay is None)
        
    Returns:
        Frame with hand overlay applied, or original frame if overlay fails
    """
    if not KIVG_HAND_OVERLAY_AVAILABLE or HandOverlay is None:
        return frame
    
    # Create or use existing hand overlay
    if hand_overlay is None:
        try:
            hand_overlay = HandOverlay(
                hand_image_path=hand_image_path,
                scale=hand_scale,
                offset=hand_offset
            )
        except Exception as e:
            print(f"  ⚠️ Failed to create HandOverlay: {e}")
            return frame
    
    if hand_overlay is None or not hand_overlay.is_loaded:
        return frame
    
    # Ensure frame is in RGBA format for overlay
    if len(frame.shape) == 3:
        if frame.shape[2] == 3:
            # BGR to RGBA
            frame_rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
        elif frame.shape[2] == 4:
            # Already BGRA or RGBA, check and convert if needed
            frame_rgba = frame.copy()
        else:
            return frame
    else:
        return frame
    
    # Apply hand overlay
    result = hand_overlay.overlay_at_position(frame_rgba, x, y)
    
    # Convert back to original format if needed
    if frame.shape[2] == 3:
        result = cv2.cvtColor(result, cv2.COLOR_RGBA2BGR)
    
    return result


def draw_kivg_layer(
    variables: Any,
    layer: Dict[str, Any],
    base_path: str,
    hand_path: Optional[str] = None,
    hand_mask_path: Optional[str] = None
) -> bool:
    """
    Draw a kivg layer by generating animation frames and writing them.
    
    This function integrates kivg's SVG animation into griboo-engine's
    video generation pipeline with support for hand overlay rendering.
    
    The layer can specify:
        - width/height: The size at which to render the SVG (default: full canvas)
        - position: Where to place the rendered SVG on the canvas (default: top-left 0,0)
        - hand_draw: Whether to show a drawing hand (default: True)
        - hand_render_mode: 'kivg' to use kivg's native HandOverlay, 'griboo' for 
          griboo-engine's method (default: 'griboo')
        - hand_image: Custom hand image path (for 'kivg' mode)
        - hand_scale: Hand image scale factor 0.0-1.0 (for 'kivg' mode, default: 0.30)
        - hand_offset: Hand offset as [x, y] tuple (for 'kivg' mode, default: [-18, -140])
    
    Args:
        variables: AllVariables object containing frame data and settings
        layer: Layer configuration dictionary with options:
            - svg_path: Path to the SVG file (required)
            - width/height: Layer dimensions
            - position: Layer position {'x': x, 'y': y}
            - fill: Whether to fill shapes (default: True)
            - animate: Whether to animate drawing (default: True)
            - anim_type: Animation type 'seq' or 'par' (default: 'seq')
            - line_width: Stroke width (default: 2)
            - line_color: Stroke color as [R, G, B, A]
            - fps: Frames per second
            - duration: Animation duration in seconds
            - hand_draw: Enable hand overlay (default: True)
            - hand_render_mode: 'kivg' or 'griboo' (default: 'griboo')
            - hand_image: Custom hand image path
            - hand_scale: Hand scale factor (default: 0.30)
            - hand_offset: Hand offset [x, y] (default: [-18, -140])
        base_path: Base path for resolving relative file paths
        hand_path: Path to hand image for overlay (used with 'griboo' mode)
        hand_mask_path: Path to hand mask for overlay (used with 'griboo' mode)
        
    Returns:
        True if successful, False otherwise
    """
    if not KIVG_AVAILABLE or Kivg is None:
        print("❌ Kivg not available, cannot draw layer")
        return False
    
    # Extract layer configuration
    svg_path = layer.get('svg_path', '')
    if not svg_path:
        print("❌ No svg_path specified in kivg layer")
        return False
    
    # Resolve svg path
    if not os.path.isabs(svg_path):
        svg_path = os.path.join(base_path, svg_path)
    
    if not os.path.exists(svg_path):
        print(f"❌ SVG file not found: {svg_path}")
        return False
    
    # Get full canvas dimensions from variables
    canvas_width = variables.resize_wd
    canvas_height = variables.resize_ht
    
    # Get layer-specific dimensions (default to full canvas if not specified)
    layer_width = layer.get('width', canvas_width)
    layer_height = layer.get('height', canvas_height)
    
    # Ensure dimensions are valid integers
    layer_width = int(layer_width) if layer_width else canvas_width
    layer_height = int(layer_height) if layer_height else canvas_height
    
    # Clamp to valid range (minimum 1 pixel, maximum canvas size)
    layer_width = max(1, min(layer_width, canvas_width * 2))
    layer_height = max(1, min(layer_height, canvas_height * 2))
    
    # Get layer position (where to place the rendered layer on the canvas)
    position = layer.get('position', {'x': 0, 'y': 0})
    if isinstance(position, dict):
        x_offset = int(position.get('x', 0))
        y_offset = int(position.get('y', 0))
    elif isinstance(position, (list, tuple)) and len(position) >= 2:
        x_offset = int(position[0])
        y_offset = int(position[1])
    else:
        x_offset = 0
        y_offset = 0
    
    # Parse layer options
    background_color = layer.get('background', '#ffffff')
    if isinstance(background_color, str):
        background = parse_color_to_rgba(background_color)
    else:
        background = (255, 255, 255, 255)
    
    # Use transparent background for the layer so it composites properly
    # The main canvas background will show through
    layer_background = (255, 255, 255, 0)  # Transparent white
    
    fill = layer.get('fill', True)
    animate = layer.get('animate', True)
    anim_type = layer.get('anim_type', 'seq')
    line_width = layer.get('line_width', layer.get('stroke_width', 2))
    
    line_color = layer.get('line_color', layer.get('stroke_color', (0, 0, 0, 255)))
    if isinstance(line_color, (list, tuple)):
        line_color = parse_color_to_rgba(line_color)
    else:
        line_color = parse_color_to_rgba(line_color)
    
    fps = layer.get('fps', variables.frame_rate)
    duration = layer.get('duration', None)
    
    # Whether to show hand during drawing
    hand_draw = layer.get('hand_draw', True)  # Default to true for consistency
    
    # Hand rendering mode: 'kivg' uses kivg's native HandOverlay, 'griboo' uses griboo-engine's method
    hand_render_mode = layer.get('hand_render_mode', 'griboo')
    
    # Hand customization options (used when hand_render_mode is 'kivg')
    custom_hand_image = layer.get('hand_image', None)
    custom_hand_scale = layer.get('hand_scale', 0.30)
    custom_hand_offset = layer.get('hand_offset', (-18, -140))
    if isinstance(custom_hand_offset, list):
        custom_hand_offset = tuple(custom_hand_offset)
    
    # Check if layer uses custom size/position
    uses_custom_size = layer_width != canvas_width or layer_height != canvas_height
    uses_custom_position = x_offset != 0 or y_offset != 0
    
    # Determine if we should use kivg's native hand rendering
    # Requirements for kivg hand rendering:
    # 1. Hand drawing is enabled
    # 2. User requested 'kivg' render mode
    # 3. HandOverlay is available from kivg module
    # 4. Layer is full canvas size (no custom dimensions)
    # 5. Layer is at origin (no custom position)
    # Note: Custom size/position requires coordinate transformation which
    #       kivg's internal hand rendering doesn't support
    wants_kivg_hand = hand_draw and hand_render_mode == 'kivg'
    kivg_hand_available = KIVG_HAND_OVERLAY_AVAILABLE and HandOverlay is not None
    supports_kivg_hand = not uses_custom_size and not uses_custom_position
    use_kivg_hand = wants_kivg_hand and kivg_hand_available and supports_kivg_hand
    
    print(f"  🎨 Generating kivg animation from: {os.path.basename(svg_path)}")
    if uses_custom_size or uses_custom_position:
        print(f"      Layer size: {layer_width}x{layer_height}")
        print(f"      Layer position: ({x_offset}, {y_offset})")
        print(f"      Canvas size: {canvas_width}x{canvas_height}")
    else:
        print(f"      Resolution: {canvas_width}x{canvas_height}")
    print(f"      Animation type: {anim_type}")
    print(f"      Fill: {fill}, Line width: {line_width}")
    print(f"      Hand draw: {hand_draw}")
    if hand_draw:
        print(f"      Hand render mode: {hand_render_mode} {'(using kivg HandOverlay)' if use_kivg_hand else '(using griboo-engine)'}")
    
    # Generate animation frames
    if use_kivg_hand:
        # Use kivg's native hand rendering directly
        frames = generate_kivg_frames_with_hand_overlay(
            svg_path=svg_path,
            width=layer_width,
            height=layer_height,
            background=background,
            fill=fill,
            animate=animate,
            anim_type=anim_type,
            line_width=line_width,
            line_color=line_color,
            fps=fps,
            duration=duration,
            hand_image=custom_hand_image,
            hand_scale=custom_hand_scale,
            hand_offset=custom_hand_offset
        )
        positions = []  # Not needed when using kivg's hand rendering
    else:
        # Generate frames WITHOUT hand (we'll add hand separately using griboo-engine's method)
        frames, positions = generate_kivg_frames_with_positions(
            svg_path=svg_path,
            width=layer_width,
            height=layer_height,
            background=layer_background if (uses_custom_size or uses_custom_position) else background,
            fill=fill,
            animate=animate,
            anim_type=anim_type,
            line_width=line_width,
            line_color=line_color,
            fps=fps,
            duration=duration
        )
    
    if not frames:
        print("  ⚠️ No frames generated from kivg")
        return False
    
    print(f"  ✅ Generated {len(frames)} animation frames")
    
    # Get base canvas from variables or create a white canvas
    if hasattr(variables, 'drawn_frame') and variables.drawn_frame is not None:
        base_canvas = variables.drawn_frame.copy()
    else:
        # Create white canvas matching video writer dimensions
        base_canvas = np.ones((canvas_height, canvas_width, 3), dtype=np.uint8) * 255
    
    # Get hand data from variables if hand_draw is enabled and NOT using kivg's native hand
    hand = None
    hand_mask_inv = None
    hand_ht = 0
    hand_wd = 0
    
    # Only load hand data if using griboo-engine's hand rendering method
    if hand_draw and not use_kivg_hand and hasattr(variables, 'hand') and variables.hand is not None:
        hand = variables.hand
        hand_mask_inv = variables.hand_mask_inv
        hand_ht = variables.hand_ht
        hand_wd = variables.hand_wd
    
    # Write frames to video writer
    # If layer has custom position/size, composite onto full canvas
    for idx, frame in enumerate(frames):
        # Start with the current canvas state
        frame_to_write = base_canvas.copy()
        
        # Composite the layer frame onto the canvas at the specified position
        if uses_custom_size or uses_custom_position:
            # Get layer frame dimensions (handle both 3 and 4 channel frames)
            layer_h, layer_w = frame.shape[:2]
            
            # Calculate the region on the canvas where the layer will be placed
            # Clamp coordinates to canvas bounds
            dst_x1 = max(0, x_offset)
            dst_y1 = max(0, y_offset)
            dst_x2 = min(canvas_width, x_offset + layer_w)
            dst_y2 = min(canvas_height, y_offset + layer_h)
            
            # Calculate the corresponding region in the source frame
            src_x1 = max(0, -x_offset)
            src_y1 = max(0, -y_offset)
            src_x2 = src_x1 + (dst_x2 - dst_x1)
            src_y2 = src_y1 + (dst_y2 - dst_y1)
            
            # Only composite if there's a valid region
            if dst_x2 > dst_x1 and dst_y2 > dst_y1:
                # Check if frame has alpha channel (4 channels: BGRA)
                if len(frame.shape) == 3 and frame.shape[2] == 4:
                    # Alpha blending with transparency
                    src_region = frame[src_y1:src_y2, src_x1:src_x2]
                    dst_region = frame_to_write[dst_y1:dst_y2, dst_x1:dst_x2]
                    blended = _alpha_blend_region(src_region, dst_region)
                    frame_to_write[dst_y1:dst_y2, dst_x1:dst_x2] = blended
                else:
                    # No alpha channel, simple copy (for 3-channel BGR frames)
                    frame_to_write[dst_y1:dst_y2, dst_x1:dst_x2] = frame[src_y1:src_y2, src_x1:src_x2]
        else:
            # Frame matches canvas size
            if len(frame.shape) == 3 and frame.shape[2] == 4:
                # Convert BGRA to BGR
                frame_to_write = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            else:
                frame_to_write = frame.copy()
        
        # Add hand overlay if enabled using griboo-engine's method
        # (Skip if using kivg's native hand rendering - already included in frames)
        if hand_draw and not use_kivg_hand and hand is not None and idx < len(positions):
            # Get the drawing position for this frame
            pos_x, pos_y = positions[idx]
            
            # Adjust position for layer offset (convert from layer coords to canvas coords)
            if uses_custom_size or uses_custom_position:
                pos_x = pos_x + x_offset
                pos_y = pos_y + y_offset
            
            # Calculate hand position (hand is typically placed with pen tip at the drawing point)
            # Use constants for offset ratios to align pen tip with drawing position
            hand_offset_x = -int(hand_wd * HAND_OFFSET_X_RATIO)
            hand_offset_y = -int(hand_ht * HAND_OFFSET_Y_RATIO)
            
            hand_x = pos_x + hand_offset_x
            hand_y = pos_y + hand_offset_y
            
            # Draw hand on frame using the same method as griboo-engine
            frame_to_write = _draw_hand_on_frame(
                frame_to_write, hand, hand_x, hand_y,
                hand_mask_inv, hand_ht, hand_wd,
                canvas_height, canvas_width
            )
        
        # NEW: Draw circle tracker at the drawing position for visualization
        if idx < len(positions):
            pos_x, pos_y = positions[idx]
            
            # Adjust position for layer offset
            if uses_custom_size or uses_custom_position:
                pos_x = pos_x + x_offset
                pos_y = pos_y + y_offset
            
            # Draw a red circle at the current path position
            frame_to_write = _draw_circle_tracker(
                frame_to_write,
                pos_x,
                pos_y,
                radius=15,  # Circle size
                color=(0, 0, 255),  # BGR: Red
                thickness=3  # Outline thickness
            )
        
        if hasattr(variables, 'video_writer') and variables.video_writer is not None:
            variables.video_writer.write(frame_to_write)
            variables.frames_written = getattr(variables, 'frames_written', 0) + 1
        
        # Update drawn_frame for compatibility with other parts of the engine
        # Store the frame WITHOUT hand for the next layer to build upon
        if hasattr(variables, 'drawn_frame'):
            # Reconstruct the frame without hand
            if uses_custom_size or uses_custom_position:
                clean_frame = base_canvas.copy()
                if dst_x2 > dst_x1 and dst_y2 > dst_y1:
                    if len(frame.shape) == 3 and frame.shape[2] == 4:
                        src_region = frame[src_y1:src_y2, src_x1:src_x2]
                        dst_region = clean_frame[dst_y1:dst_y2, dst_x1:dst_x2]
                        blended = _alpha_blend_region(src_region, dst_region)
                        clean_frame[dst_y1:dst_y2, dst_x1:dst_x2] = blended
                    else:
                        clean_frame[dst_y1:dst_y2, dst_x1:dst_x2] = frame[src_y1:src_y2, src_x1:src_x2]
                variables.drawn_frame = clean_frame
            else:
                if len(frame.shape) == 3 and frame.shape[2] == 4:
                    variables.drawn_frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                else:
                    variables.drawn_frame = frame.copy()
    
    return True


def _draw_circle_tracker(
    frame: np.ndarray,
    x: int,
    y: int,
    radius: int = 10,
    color: Tuple[int, int, int] = (255, 0, 0),  # BGR: Red
    thickness: int = 2
) -> np.ndarray:
    """
    Draw a circle at the current drawing position to track the path.
    
    Args:
        frame: The frame to draw on (BGR)
        x: X coordinate of circle center
        y: Y coordinate of circle center
        radius: Circle radius in pixels
        color: Circle color in BGR format
        thickness: Line thickness (-1 for filled circle)
        
    Returns:
        Frame with circle drawn
    """
    result = frame.copy()
    cv2.circle(result, (int(x), int(y)), radius, color, thickness)
    return result


def _draw_hand_on_frame(
    drawing: np.ndarray,
    hand: np.ndarray,
    hand_x: int,
    hand_y: int,
    hand_mask_inv: np.ndarray,
    hand_ht: int,
    hand_wd: int,
    img_ht: int,
    img_wd: int
) -> np.ndarray:
    """
    Draw hand overlay on a frame.
    
    This is a local implementation similar to griboo-engine's draw_hand_on_img
    to avoid circular imports.
    
    Args:
        drawing: The frame to draw on (BGR)
        hand: Hand image (BGR, pre-processed)
        hand_x: X coordinate for hand placement
        hand_y: Y coordinate for hand placement
        hand_mask_inv: Inverse mask for hand (normalized 0-1)
        hand_ht: Hand image height
        hand_wd: Hand image width
        img_ht: Frame height
        img_wd: Frame width
        
    Returns:
        Frame with hand overlay
    """
    # Calculate intersection with image bounds
    x_start = max(0, hand_x)
    y_start = max(0, hand_y)
    x_end = min(img_wd, hand_x + hand_wd)
    y_end = min(img_ht, hand_y + hand_ht)
    
    # Check if there is any overlap
    if x_end <= x_start or y_end <= y_start:
        return drawing
    
    # Calculate crop coordinates within the hand image
    hand_x_start = x_start - hand_x
    hand_y_start = y_start - hand_y
    hand_x_end = hand_x_start + (x_end - x_start)
    hand_y_end = hand_y_start + (y_end - y_start)
    
    hand_cropped = hand[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
    hand_mask_inv_cropped = hand_mask_inv[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
    
    # Create 3-channel mask
    hand_mask_inv_3ch = np.stack([hand_mask_inv_cropped] * 3, axis=2)
    
    # Blend hand onto drawing
    drawing[y_start:y_end, x_start:x_end] = (
        drawing[y_start:y_end, x_start:x_end] * hand_mask_inv_3ch + hand_cropped
    ).astype(np.uint8)
    
    return drawing


def extract_kivg_path_points_simple(svg_path: str) -> List[Dict[str, Any]]:
    """
    Extract path points from an SVG file using a simple approach.
    
    This function parses the SVG and extracts key points along the paths.
    
    Args:
        svg_path: Path to the SVG file
        
    Returns:
        List of point dictionaries with 'x', 'y' keys
    """
    points = []
    
    try:
        from xml.dom import minidom
        
        doc = minidom.parse(svg_path)
        svg_element = doc.getElementsByTagName("svg")[0]
        
        # Get viewBox dimensions
        viewbox = svg_element.getAttribute("viewBox")
        if viewbox:
            parts = viewbox.replace(",", " ").split()
            if len(parts) >= 4:
                svg_width = float(parts[2])
                svg_height = float(parts[3])
        else:
            svg_width = float(svg_element.getAttribute("width") or 512)
            svg_height = float(svg_element.getAttribute("height") or 512)
        
        # Parse path elements
        for path_elem in doc.getElementsByTagName("path"):
            d = path_elem.getAttribute("d")
            if d:
                # Simple parsing of path data
                path_points = parse_path_d_simple(d)
                points.extend(path_points)
        
        doc.unlink()
    except Exception as e:
        print(f"  ⚠️ Error parsing SVG: {e}")
    
    return points


def parse_path_d_simple(d: str) -> List[Dict[str, Any]]:
    """
    Simple parser for SVG path 'd' attribute.
    
    This extracts key points from the path for positioning purposes.
    
    Args:
        d: The 'd' attribute value from an SVG path element
        
    Returns:
        List of point dictionaries with 'x', 'y' keys
    """
    points = []
    
    import re
    
    # Split path into commands
    # This regex matches command letters followed by their coordinates
    commands = re.findall(r'([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)', d)
    
    current_x, current_y = 0.0, 0.0
    
    for cmd, params in commands:
        # Parse coordinate pairs
        coords = re.findall(r'[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?', params)
        coords = [float(c) for c in coords]
        
        if cmd == 'M':  # Move to (absolute)
            if len(coords) >= 2:
                current_x, current_y = coords[0], coords[1]
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd == 'm':  # Move to (relative)
            if len(coords) >= 2:
                current_x += coords[0]
                current_y += coords[1]
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd == 'L':  # Line to (absolute)
            i = 0
            while i + 1 < len(coords):
                current_x, current_y = coords[i], coords[i + 1]
                points.append({'x': current_x, 'y': current_y})
                i += 2
                
        elif cmd == 'l':  # Line to (relative)
            i = 0
            while i + 1 < len(coords):
                current_x += coords[i]
                current_y += coords[i + 1]
                points.append({'x': current_x, 'y': current_y})
                i += 2
                
        elif cmd == 'H':  # Horizontal line (absolute)
            for c in coords:
                current_x = c
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd == 'h':  # Horizontal line (relative)
            for c in coords:
                current_x += c
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd == 'V':  # Vertical line (absolute)
            for c in coords:
                current_y = c
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd == 'v':  # Vertical line (relative)
            for c in coords:
                current_y += c
                points.append({'x': current_x, 'y': current_y})
                
        elif cmd in ('C', 'c'):  # Cubic bezier
            # For bezier, we sample the endpoint
            i = 0
            while i + 5 < len(coords):
                if cmd == 'C':
                    current_x, current_y = coords[i + 4], coords[i + 5]
                else:
                    current_x += coords[i + 4]
                    current_y += coords[i + 5]
                points.append({'x': current_x, 'y': current_y})
                i += 6
                
        elif cmd in ('S', 's'):  # Smooth cubic bezier
            i = 0
            while i + 3 < len(coords):
                if cmd == 'S':
                    current_x, current_y = coords[i + 2], coords[i + 3]
                else:
                    current_x += coords[i + 2]
                    current_y += coords[i + 3]
                points.append({'x': current_x, 'y': current_y})
                i += 4
                
        elif cmd in ('Q', 'q'):  # Quadratic bezier
            i = 0
            while i + 3 < len(coords):
                if cmd == 'Q':
                    current_x, current_y = coords[i + 2], coords[i + 3]
                else:
                    current_x += coords[i + 2]
                    current_y += coords[i + 3]
                points.append({'x': current_x, 'y': current_y})
                i += 4
                
        elif cmd in ('T', 't'):  # Smooth quadratic bezier
            i = 0
            while i + 1 < len(coords):
                if cmd == 'T':
                    current_x, current_y = coords[i], coords[i + 1]
                else:
                    current_x += coords[i]
                    current_y += coords[i + 1]
                points.append({'x': current_x, 'y': current_y})
                i += 2
                
        elif cmd in ('Z', 'z'):  # Close path
            # Return to first point of current subpath
            if points:
                points.append({'x': points[0]['x'], 'y': points[0]['y']})
    
    return points


def extract_kivg_path_points(svg_path: str, sampling: int = 1) -> List[Dict[str, Any]]:
    """
    Extract path points from an SVG file using kivg's parsing.
    
    This function uses kivg's SVG parser to extract path data,
    which can then be used for path_follow animations.
    
    Args:
        svg_path: Path to the SVG file
        sampling: Sample every Nth point (1 = all points)
        
    Returns:
        List of point dictionaries with 'x', 'y', 'pen_up', 'is_closed' keys
    """
    if not KIVG_AVAILABLE:
        print("⚠️ Kivg not available, using simple extraction")
        simple_points = extract_kivg_path_points_simple(svg_path)
        # Add pen_up and is_closed fields
        for i, p in enumerate(simple_points):
            p['pen_up'] = False
            p['is_closed'] = False
        if simple_points:
            simple_points[-1]['pen_up'] = True
        return simple_points
    
    if not os.path.exists(svg_path):
        print(f"⚠️ SVG file not found: {svg_path}")
        return []
    
    try:
        from kivg.drawing.manager import DrawingManager
        from kivg.main import PropertyHolder
        from svg.path.path import Line, CubicBezier, Move, Close
        
        # Parse the SVG
        svg_size, closed_shapes, path_elements = DrawingManager.process_path_data(svg_path)
        
        # Create a property holder for coordinate transformation
        widget = PropertyHolder(width=int(svg_size[0]), height=int(svg_size[1]))
        
        points = []
        segment_points = []
        
        for element in path_elements:
            if isinstance(element, Move):
                # Start of a new subpath
                if segment_points:
                    # Mark the last point of previous segment as pen_up
                    last_point = segment_points[-1]
                    last_point['pen_up'] = True
                    points.extend(segment_points)
                segment_points = []
                
                # Add the move point
                x = element.start.real
                y = element.start.imag
                segment_points.append({
                    'x': float(x),
                    'y': float(y),
                    'pen_up': False,
                    'is_closed': False
                })
                
            elif isinstance(element, Line):
                # Add line endpoint
                x = element.end.real
                y = element.end.imag
                segment_points.append({
                    'x': float(x),
                    'y': float(y),
                    'pen_up': False,
                    'is_closed': False
                })
                
            elif isinstance(element, CubicBezier):
                # Sample points along the bezier curve
                num_samples = max(10, int(20 / sampling))
                for t in np.linspace(0, 1, num_samples):
                    # Cubic bezier formula
                    b0 = (1 - t) ** 3
                    b1 = 3 * t * (1 - t) ** 2
                    b2 = 3 * t ** 2 * (1 - t)
                    b3 = t ** 3
                    
                    x = (b0 * element.start.real + 
                         b1 * element.control1.real + 
                         b2 * element.control2.real + 
                         b3 * element.end.real)
                    y = (b0 * element.start.imag + 
                         b1 * element.control1.imag + 
                         b2 * element.control2.imag + 
                         b3 * element.end.imag)
                    
                    segment_points.append({
                        'x': float(x),
                        'y': float(y),
                        'pen_up': False,
                        'is_closed': False
                    })
                    
            elif isinstance(element, Close):
                # Close the current path
                if segment_points:
                    # Mark the last point as closing the path
                    last_point = segment_points[-1]
                    last_point['pen_up'] = True
                    last_point['is_closed'] = True
                    points.extend(segment_points)
                    segment_points = []
        
        # Add any remaining segment points
        if segment_points:
            last_point = segment_points[-1]
            last_point['pen_up'] = True
            points.extend(segment_points)
        
        # Apply sampling
        if sampling > 1:
            sampled_points = []
            for i, point in enumerate(points):
                if i % sampling == 0 or point.get('pen_up', False):
                    sampled_points.append(point)
            points = sampled_points
        
        print(f"  📍 Extracted {len(points)} path points from SVG")
        return points
        
    except Exception as e:
        print(f"  ⚠️ Error extracting path points: {e}")
        import traceback
        traceback.print_exc()
        return []


def get_kivg_svg_info(svg_path: str) -> Dict[str, Any]:
    """
    Get information about an SVG file using kivg's parser.
    
    Args:
        svg_path: Path to the SVG file
        
    Returns:
        Dictionary with SVG information:
            - 'width': SVG width
            - 'height': SVG height
            - 'num_paths': Number of path elements
            - 'has_fill': Whether paths have fill colors
    """
    if not os.path.exists(svg_path):
        return {'error': f'File not found: {svg_path}', 'width': 512, 'height': 512}
    
    # Try simple parsing first (doesn't require kivg)
    try:
        from xml.dom import minidom
        
        doc = minidom.parse(svg_path)
        svg_element = doc.getElementsByTagName("svg")[0]
        
        # Get dimensions from viewBox or width/height attributes
        viewbox = svg_element.getAttribute("viewBox")
        if viewbox:
            parts = viewbox.replace(",", " ").split()
            if len(parts) >= 4:
                width = float(parts[2])
                height = float(parts[3])
            else:
                width = float(svg_element.getAttribute("width") or 512)
                height = float(svg_element.getAttribute("height") or 512)
        else:
            width = float(svg_element.getAttribute("width") or 512)
            height = float(svg_element.getAttribute("height") or 512)
        
        # Count paths
        paths = doc.getElementsByTagName("path")
        num_paths = len(paths)
        
        # Check for fills
        has_fill = False
        for path in paths:
            fill = path.getAttribute("fill")
            if fill and fill.lower() not in ('none', 'transparent', ''):
                has_fill = True
                break
        
        doc.unlink()
        
        return {
            'width': width,
            'height': height,
            'num_paths': num_paths,
            'has_fill': has_fill
        }
        
    except Exception as e:
        return {'error': str(e), 'width': 512, 'height': 512}
