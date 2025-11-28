import os, stat, shutil
import sys
import subprocess
from pathlib import Path
import time
import math
import json
import datetime
import cv2
import numpy as np
import argparse
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import urllib.request
import urllib.error
import tempfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import queue
import multiprocessing
import hashlib
import functools
import cairosvg  # Added for SVG rasterization
# Helper function to convert hex color to BGR
def parse_color(color_value):
    if isinstance(color_value, str) and color_value.startswith('#'):
        hex_color = color_value.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return (rgb[2], rgb[1], rgb[0])  # BGR for OpenCV
    elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:
        return (color_value[2], color_value[1], color_value[0])
    return color_value

# Add docs directory to Python path for module imports
docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
if os.path.exists(docs_dir) and docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

# Import intelligent cache system for performance
try:
    from intelligent_cache import get_cache, reset_cache
    CACHE_AVAILABLE = True
except ImportError:
    CACHE_AVAILABLE = False
    print("⚠️ Warning: intelligent_cache module not available. Caching disabled.")

# Import SVG points cache for performance optimization
try:
    from svg_points_cache import get_svg_cache, scale_points
    SVG_CACHE_AVAILABLE = True
except ImportError:
    SVG_CACHE_AVAILABLE = False
    print("⚠️ Warning: svg_points_cache module not available. SVG caching disabled.")

# Import font path cache for performance optimization
try:
    from font_path_cache import get_font_cache
    FONT_CACHE_AVAILABLE = True
except ImportError:
    FONT_CACHE_AVAILABLE = False
    print("⚠️ Warning: font_path_cache module not available. Font path caching disabled.")

# Import image processing cache for performance optimization
try:
    from image_cache import get_image_cache
    IMAGE_CACHE_AVAILABLE = True
except ImportError:
    IMAGE_CACHE_AVAILABLE = False
    print("⚠️ Warning: image_cache module not available. Image caching disabled.")

# Import multithreading engine for parallel processing
try:
    from multithread_engine import get_engine, shutdown_engine, batch_process_with_threads
    MULTITHREAD_AVAILABLE = True
except ImportError:
    MULTITHREAD_AVAILABLE = False
    print("⚠️ Warning: multithread_engine module not available. Single-threaded mode.")

# Import performance optimizer module
try:
    from performance_optimizer import (
        PerformanceOptimizer, RenderCheckpoint, ProgressTracker,
        RenderQueue, parse_quality_preset, process_batch
    )
    PERFORMANCE_MODULE_AVAILABLE = True
except ImportError:
    PERFORMANCE_MODULE_AVAILABLE = False
    print("⚠️ Warning: performance_optimizer module not available. Performance features disabled.")

# Import libraries for multilingual text support
try:
    from arabic_reshaper import reshape
    from bidi.algorithm import get_display
    BIDI_SUPPORT = True
except ImportError:
    # Fonctions de remplacement (fallback) si les librairies ne sont pas trouvées
    def reshape(text):
        return text
    def get_display(text):
        return text
    BIDI_SUPPORT = False
    print("  ⚠️ Warning: Librairies RTL/Bidirectional non trouvées. Le rendu du texte Arabe/Hébreu pourrait être incorrect.")



# Import export formats module
try:
    from export_formats import (
        export_gif, export_webm, export_png_sequence,
        export_with_transparency, export_lossless, export_hls,
        get_social_media_preset, list_social_media_presets,
        print_social_media_presets
    )
    EXPORT_FORMATS_AVAILABLE = True
except ImportError:
    EXPORT_FORMATS_AVAILABLE = False
    print("⚠️ Warning: export_formats module not available. Advanced export features disabled.")

# Import audio manager module
try:
    from audio_manager import (
        AudioManager, add_audio_to_video, process_audio_config,
        process_slide_audio, PYDUB_AVAILABLE
    )
    AUDIO_MODULE_AVAILABLE = True
except ImportError:
    AUDIO_MODULE_AVAILABLE = False
    PYDUB_AVAILABLE = False
    print("⚠️ Warning: audio_manager module not available. Audio features disabled.")

# Import particle system module
try:
    from particle_system import (
        ParticleSystem, ParticleEmitter, Particle,
        apply_particle_effect
    )
    PARTICLE_SYSTEM_AVAILABLE = True
except ImportError:
    PARTICLE_SYSTEM_AVAILABLE = False
    print("⚠️ Warning: particle_system module not available. Particle effects disabled.")

# Import SVG support module
try:
    import cairosvg
    SVG_SUPPORT = True
except ImportError:
    SVG_SUPPORT = False
    print("⚠️ Warning: cairosvg module not available. SVG images cannot be loaded.")

# Import intelligent eraser module
try:
    from whiteboard_modules.intelligent_eraser import (
        detect_content_overlap, suggest_pre_erase,
        apply_layer_specific_erase, create_erase_mask,
        erase_with_mask, analyze_erase_impact
    )
    INTELLIGENT_ERASER_AVAILABLE = True
except ImportError:
    INTELLIGENT_ERASER_AVAILABLE = False
    print("⚠️ Warning: intelligent_eraser module not available. Smart eraser features disabled.")

# Import layer morphing module
try:
    from whiteboard_modules.layer_morphing import (
        morph_between_layers, morph_layer_sequence,
        morph_with_content_alignment, create_morph_with_path,
        get_morph_preview_grid
    )
    LAYER_MORPHING_AVAILABLE = True
except ImportError:
    LAYER_MORPHING_AVAILABLE = False
    print("⚠️ Warning: layer_morphing module not available. Layer morphing features disabled.")

# Import kivg integration module for SVG line animation
try:
    from kivg_integration import (
        is_kivg_available, generate_kivg_frames, draw_kivg_layer,
        extract_kivg_path_points, get_kivg_svg_info,
        parse_color_to_rgba, parse_color_to_bgr,
        generate_kivg_frames_with_positions
    )
    KIVG_INTEGRATION_AVAILABLE = is_kivg_available()
except ImportError:
    KIVG_INTEGRATION_AVAILABLE = False
    print("⚠️ Warning: kivg_integration module not available. Kivg draw features disabled.")

# from kivy.clock import Clock # COMMENTÉ: Remplacé par un appel direct pour CLI

# --- Variables Globales ---
if getattr(sys, 'frozen', False):
    # Exécuté en tant que bundle PyInstaller
    base_path = sys._MEIPASS
else:
    # Exécuté dans un environnement Python normal
    base_path = os.path.dirname(os.path.abspath(__file__))
    
# Assurez-vous que le répertoire 'data/images' existe par rapport à base_path
images_path = os.path.join(base_path, 'data', 'images')
hand_path = os.path.join(images_path, 'drawing-hand.png')
hand_mask_path = os.path.join(images_path, 'hand-mask.png')
# Push-specific hand images (optional)
# Support multiple extensions/names for backwards compatibility
push_hand_candidates = [
    os.path.join(images_path, 'push_hand_real.jpg'),
    os.path.join(images_path, 'push_hand_real.png'),
    os.path.join(images_path, 'push_hand.png'),
    os.path.join(images_path, 'push-hand.png'),
]
push_hand_mask_candidates = [
    os.path.join(images_path, 'push_hand_mask.png'),
    os.path.join(images_path, 'push-hand-mask.png'),
    os.path.join(images_path, 'push_hand_mask.jpg'),
]
push_hand_path = None
push_hand_mask_path = None
for p in push_hand_candidates:
    if os.path.exists(p):
        push_hand_path = p
        break
for p in push_hand_mask_candidates:
    if os.path.exists(p):
        push_hand_mask_path = p
        break
save_path = os.path.join(base_path, "save_videos")
platform = "linux"

# Default values for video generation
DEFAULT_FRAME_RATE = 30
DEFAULT_SPLIT_LEN = 15
DEFAULT_OBJECT_SKIP_RATE = 8
DEFAULT_BG_OBJECT_SKIP_RATE = 20
DEFAULT_MAIN_IMG_DURATION = 3
DEFAULT_CRF = 18  # Lower = better quality (0-51, 18 is visually lossless)
MAX_TEXT_DISPLAY_LENGTH = 50  # Maximum characters to show in text layer display

# Text threshold constants for proper filled text detection
TEXT_THRESHOLD = 240  # Pixel intensity threshold for text detection (0-255)
WHITE_RATIO_THRESHOLD = 0.7  # Ratio of white pixels to determine if image is text-only

# Synthetic text styling constants
SYNTHETIC_BOLD_STROKE_DIVISOR = 20  # Divide font size by this to get stroke width for bold
SYNTHETIC_ITALIC_SHEAR_ANGLE = -15  # Shear angle in degrees for italic effect (negative = rightward slant)

# Path follow animation constants
PATH_FOLLOW_PIXEL_THRESHOLD = 250  # OK, garde ça
PATH_FOLLOW_VERTICAL_BAND_SIZE = 50  # OK
PATH_FOLLOW_DRAW_RADIUS = 2  # Rayon pour des lignes lisses et arrondies (augmenté de 1 à 2 pour éviter les bords pointus)
PATH_FOLLOW_CAP_RADIUS_BUFFER = 2  # Rayon supplémentaire pour les extrémités (pen_up)
PATH_FOLLOW_MASK_DILATION_BUFFER = 5  # OK
PATH_FOLLOW_PROGRESS_INTERVAL = 500  # OK
PATH_FOLLOW_DEFAULT_JITTER = 2.0  # OK
PATH_FOLLOW_DEFAULT_SPEED_VARIATION = 0.2  # OK
PATH_FOLLOW_DEFAULT_SAMPLING = 5  # Increased from 3 for faster rendering (skip more points)
PATH_FOLLOW_DEFAULT_REVEAL_RADIUS = 15  # Rayon du cercle de révélation pour le mode reveal

# Hand/pen tip offset constants for proper alignment with SVG stroke paths
# These ratios define where the pen tip is located within the cropped hand image
# The hand is offset so that the pen tip aligns with the drawing point on the stroke
HAND_PEN_TIP_OFFSET_X_RATIO = 0.56  # Pen tip X position: 56% from left edge of hand image
HAND_PEN_TIP_OFFSET_Y_RATIO = 1.0   # Pen tip Y position: 100% from top (at bottom edge)

# Aspect ratio warning threshold for non-uniform scaling detection
ASPECT_RATIO_WARNING_THRESHOLD = 0.05  # Warn if aspect ratios differ by more than 5%

def check_aspect_ratio_and_warn(source_width, source_height, target_width, target_height, content_type="content"):
    """
    Check if scaling from source to target dimensions causes non-uniform scaling.
    
    Args:
        source_width: Original width of the content
        source_height: Original height of the content
        target_width: Target width to scale to
        target_height: Target height to scale to
        content_type: Description of content being scaled (for warning message)
        
    Returns:
        bool: True if aspect ratios differ significantly, False otherwise
    """
    if source_width <= 0 or source_height <= 0 or target_width <= 0 or target_height <= 0:
        return False
    
    source_aspect = source_width / source_height
    target_aspect = target_width / target_height
    aspect_diff = abs(source_aspect - target_aspect) / source_aspect
    
    if aspect_diff > ASPECT_RATIO_WARNING_THRESHOLD:
        # Calculate suggested dimensions to maintain aspect ratio
        suggested_height = target_width / source_aspect
        suggested_width = target_height * source_aspect
        
        print(f"    ⚠️  NON-UNIFORM SCALING DETECTED: {content_type} aspect ratio {source_aspect:.2f} != target aspect ratio {target_aspect:.2f}")
        print(f"        This will cause distortion. Consider using one of these dimensions:")
        print(f"        - width: {target_width}, height: {suggested_height:.0f}")
        print(f"        - width: {suggested_width:.0f}, height: {target_height}")
        return True
    
    return False

# Font configuration cache
_FONT_CONFIG_CACHE = None
_FONT_CONFIG_PATH = None

def load_font_config(config_path=None):
    """Load font configuration from JSON file.
    
    Args:
        config_path: Optional path to font config file. If None, uses default 'fonts.json' in base_path.
        
    Returns:
        Dictionary mapping font names to their .ttf file paths, or empty dict if file doesn't exist
    """
    global _FONT_CONFIG_CACHE, _FONT_CONFIG_PATH
    
    # Determine config path
    if config_path is None:
        config_path = os.path.join(base_path, 'fonts.json')
    
    # Return cached config if already loaded from the same path
    if _FONT_CONFIG_CACHE is not None and _FONT_CONFIG_PATH == config_path:
        return _FONT_CONFIG_CACHE
    
    # Load config file
    if not os.path.exists(config_path):
        _FONT_CONFIG_CACHE = {}
        _FONT_CONFIG_PATH = config_path
        return _FONT_CONFIG_CACHE
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        _FONT_CONFIG_CACHE = config.get('fonts', {})
        _FONT_CONFIG_PATH = config_path
        return _FONT_CONFIG_CACHE
    except Exception as e:
        print(f"  ⚠️ Warning: Could not load font config from {config_path}: {e}")
        _FONT_CONFIG_CACHE = {}
        _FONT_CONFIG_PATH = config_path
        return _FONT_CONFIG_CACHE

def scan_system_fonts():
    """Scan system for available fonts and their paths.
    
    Returns:
        Dictionary mapping font family names to their file paths
    """
    import platform
    import glob
    
    font_paths = {}
    system = platform.system()
    
    # Common font directories for different OS
    if system == "Windows":
        search_dirs = [
            "C:\\Windows\\Fonts",
            os.path.expanduser("~\\AppData\\Local\\Microsoft\\Windows\\Fonts")
        ]
    elif system == "Darwin":  # macOS
        search_dirs = [
            "/Library/Fonts",
            "/System/Library/Fonts",
            os.path.expanduser("~/Library/Fonts")
        ]
    else:  # Linux and others
        search_dirs = [
            "/usr/share/fonts",
            "/usr/local/share/fonts",
            os.path.expanduser("~/.fonts"),
            os.path.expanduser("~/.local/share/fonts")
        ]
    
    # Find all .ttf and .otf files
    for search_dir in search_dirs:
        if not os.path.exists(search_dir):
            continue
        
        for ext in ['ttf', 'TTF', 'otf', 'OTF']:
            pattern = os.path.join(search_dir, f'**/*.{ext}')
            for font_file in glob.glob(pattern, recursive=True):
                try:
                    # Try to extract font family name from the file
                    font = TTFont(font_file)
                    name_table = font['name']
                    
                    # Get font family name (ID 1)
                    family_name = None
                    for record in name_table.names:
                        if record.nameID == 1:  # Font Family name
                            if record.platformID == 3:  # Windows
                                family_name = record.toUnicode()
                                break
                            elif record.platformID == 1:  # Mac
                                family_name = record.toUnicode()
                    
                    if family_name:
                        # Determine style from file name or font metadata
                        file_lower = os.path.basename(font_file).lower()
                        if 'bold' in file_lower and 'italic' in file_lower:
                            style = 'bold_italic'
                        elif 'bold' in file_lower:
                            style = 'bold'
                        elif 'italic' in file_lower or 'oblique' in file_lower:
                            style = 'italic'
                        else:
                            style = 'normal'
                        
                        if family_name not in font_paths:
                            font_paths[family_name] = {}
                        
                        # Only add if this style doesn't exist or if path is shorter (prefer main fonts directory)
                        if style not in font_paths[family_name] or len(font_file) < len(font_paths[family_name][style]):
                            font_paths[family_name][style] = font_file
                    
                    font.close()
                except Exception as e:
                    # Skip fonts that can't be read
                    continue
    
    return font_paths

def generate_font_config(output_path=None, include_system_fonts=True):
    """Generate font configuration file with available fonts.
    
    Args:
        output_path: Path to save fonts.json. If None, uses default location.
        include_system_fonts: If True, includes system fonts. If False, only custom fonts.
    
    Returns:
        Number of fonts found and added to configuration
    """
    if output_path is None:
        output_path = os.path.join(base_path, 'fonts.json')
    
    # Load existing config if it exists
    existing_config = {}
    if os.path.exists(output_path):
        try:
            with open(output_path, 'r', encoding='utf-8') as f:
                existing_config = json.load(f)
        except Exception as e:
            print(f"  ⚠️ Warning: Could not load existing config: {e}")
    
    fonts_dict = existing_config.get('fonts', {})
    initial_count = len(fonts_dict)
    
    if include_system_fonts:
        print("  🔍 Scanning system for fonts...")
        system_fonts = scan_system_fonts()
        
        for font_name, styles in system_fonts.items():
            if font_name not in fonts_dict:
                fonts_dict[font_name] = styles
                print(f"  ✅ Added: {font_name} ({', '.join(styles.keys())})")
    
    # Add fonts from local fonts directory
    local_fonts_dir = os.path.join(base_path, 'fonts')
    if os.path.exists(local_fonts_dir):
        print(f"  🔍 Scanning local fonts directory: {local_fonts_dir}")
        for root, dirs, files in os.walk(local_fonts_dir):
            for file in files:
                if file.endswith(('.ttf', '.TTF', '.otf', '.OTF')):
                    font_path = os.path.join(root, file)
                    rel_path = os.path.relpath(font_path, base_path)
                    
                    try:
                        font = TTFont(font_path)
                        name_table = font['name']
                        
                        family_name = None
                        for record in name_table.names:
                            if record.nameID == 1:
                                if record.platformID == 3:
                                    family_name = record.toUnicode()
                                    break
                                elif record.platformID == 1:
                                    family_name = record.toUnicode()
                        
                        if family_name:
                            file_lower = file.lower()
                            if 'bold' in file_lower and 'italic' in file_lower:
                                style = 'bold_italic'
                            elif 'bold' in file_lower:
                                style = 'bold'
                            elif 'italic' in file_lower or 'oblique' in file_lower:
                                style = 'italic'
                            else:
                                style = 'normal'
                            
                            if family_name not in fonts_dict:
                                fonts_dict[family_name] = {}
                            
                            fonts_dict[family_name][style] = rel_path
                            print(f"  ✅ Added local: {family_name} ({style})")
                        
                        font.close()
                    except Exception as e:
                        print(f"  ⚠️ Could not process {file}: {e}")
    
    # Save configuration
    config = {'fonts': fonts_dict}
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        new_count = len(fonts_dict)
        added = new_count - initial_count
        print(f"\n  ✅ Font configuration saved to: {output_path}")
        print(f"  📊 Total fonts: {new_count} ({added} new)")
        return new_count
    except Exception as e:
        print(f"  ❌ Error saving font configuration: {e}")
        return 0

def list_available_fonts():
    """List all available fonts from configuration and system.
    
    Returns:
        Dictionary of available fonts
    """
    # Load from config
    font_config = load_font_config()
    
    # Also scan system fonts
    system_fonts = scan_system_fonts()
    
    # Merge
    all_fonts = {**system_fonts, **font_config}
    
    print("\n📝 Available Fonts:")
    print("=" * 60)
    
    for font_name in sorted(all_fonts.keys()):
        styles = all_fonts[font_name]
        if isinstance(styles, dict):
            style_list = ', '.join(styles.keys())
            print(f"  {font_name:<40} [{style_list}]")
        else:
            print(f"  {font_name:<40} [from config]")
    
    print("=" * 60)
    print(f"Total: {len(all_fonts)} fonts")
    
    return all_fonts

# --- Classes et Fonctions ---

def normalize_position(position, width, height):
    """Normalize position parameter to dictionary format.
    
    Handles various position formats:
    - Dictionary: {'x': x, 'y': y} - returned as-is
    - String: 'center', 'top-left', 'top-right', 'bottom-left', 'bottom-right' - converted to dict
    - List: [x, y] - converted to dict
    
    Args:
        position: Position parameter (dict, string, or list)
        width: Canvas width (used for calculating position from strings)
        height: Canvas height (used for calculating position from strings)
        
    Returns:
        Dictionary with 'x' and 'y' keys
    """
    if isinstance(position, dict):
        # Already a dictionary, return as-is
        return position
    elif isinstance(position, str):
        # Convert string position to coordinates
        position_lower = position.lower()
        if position_lower == 'center':
            return {'x': width // 2, 'y': height // 2}
        elif position_lower in ['top-left', 'topleft']:
            return {'x': 0, 'y': 0}
        elif position_lower in ['top-right', 'topright']:
            return {'x': width, 'y': 0}
        elif position_lower in ['bottom-left', 'bottomleft']:
            return {'x': 0, 'y': height}
        elif position_lower in ['bottom-right', 'bottomright']:
            return {'x': width, 'y': height}
        else:
            # Unknown string, default to center
            print(f"    ⚠️ Unknown position string '{position}', defaulting to center")
            return {'x': width // 2, 'y': height // 2}
    elif isinstance(position, (list, tuple)) and len(position) >= 2:
        # Convert list/tuple to dictionary
        return {'x': position[0], 'y': position[1]}
    else:
        # Invalid format, default to (0, 0)
        print(f"    ⚠️ Invalid position format '{position}', defaulting to (0, 0)")
        return {'x': 0, 'y': 0}

def load_image_from_url_or_path(image_source):
    """Charge une image depuis une URL ou un chemin local.
    
    Args:
        image_source: URL (http/https) ou chemin local de l'image
        
    Returns:
        numpy array (BGR) de l'image, ou None si erreur
    """
    if isinstance(image_source, str) and (image_source.startswith('http://') or image_source.startswith('https://')):
        # C'est une URL - télécharger et charger
        try:
            print(f"    📥 Téléchargement de l'image depuis URL...")
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                tmp_path = tmp_file.name
                urllib.request.urlretrieve(image_source, tmp_path)
            
            # Charger l'image téléchargée
            img = cv2.imread(tmp_path)
            
            # Nettoyer le fichier temporaire
            try:
                os.unlink(tmp_path)
            except (OSError, FileNotFoundError):
                pass
            
            if img is None:
                print(f"    ⚠️ Impossible de lire l'image téléchargée")
                return None
            
            print(f"    ✅ Image téléchargée avec succès")
            return img
        except urllib.error.URLError as e:
            print(f"    ⚠️ Erreur de téléchargement: {e}")
            return None
        except Exception as e:
            print(f"    ⚠️ Erreur lors du chargement de l'URL: {e}")
            return None
    else:
        # C'est un chemin local
        if not os.path.exists(image_source):
            print(f"    ⚠️ Fichier local introuvable: {image_source}")
            return None
        
        # Check if it's an SVG file
        if image_source.lower().endswith('.svg'):
            if not SVG_SUPPORT:
                print(f"    ⚠️ Impossible de lire l'image SVG: {image_source}")
                print(f"    💡 Conseil: Installez cairosvg avec 'pip install cairosvg' pour supporter les fichiers SVG")
                return None
            
            try:
                # Convert SVG to PNG using cairosvg
                with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                    tmp_path = tmp_file.name
                    cairosvg.svg2png(url=image_source, write_to=tmp_path)
                
                # Load the converted PNG
                img = cv2.imread(tmp_path)
                
                # Clean up temporary file
                try:
                    os.unlink(tmp_path)
                except (OSError, FileNotFoundError):
                    pass
                
                if img is None:
                    print(f"    ⚠️ Impossible de lire l'image SVG convertie: {image_source}")
                    return None
                
                print(f"    ✅ Image SVG chargée avec succès: {image_source}")
                return img
            except Exception as e:
                svg_temp_file = None
                # Sanitize the path string (strip spaces and quotes)
                if isinstance(svg_path, str):
                    svg_path = svg_path.strip().strip('"').strip("'")

                # Resolve svg path: support both local paths and http/https URLs
                try:
                    from path_extractor import is_url, handle_file_or_url
                except Exception:
                    is_url = None
                    handle_file_or_url = None

                if is_url and isinstance(svg_path, str) and is_url(svg_path):
        # Load image with alpha channel if present
                        # Re-use path_extractor helper to download URL to temp file
                        svg_local_path, is_temp = handle_file_or_url(svg_path)
            return None
        
        # Handle transparency (alpha channel) - convert to white background
        if len(img.shape) == 3 and img.shape[2] == 4:  # Has alpha channel
            # Split channels
            bgr = img[:, :, :3]
            alpha = img[:, :, 3] / 255.0  # Normalize alpha to 0-1
            
            # Create white background
            white_bg = np.ones_like(bgr) * 255
            
            # Alpha blend: result = foreground * alpha + background * (1 - alpha)
            alpha_3ch = np.stack([alpha] * 3, axis=2)
            img = (bgr * alpha_3ch + white_bg * (1 - alpha_3ch)).astype(np.uint8)
        
        return img

def resolve_font_path(font_name, style='normal'):
    """Resolve font family name to actual font file path.
    
    This function first checks the fonts.json configuration file for a mapping,
    then falls back to using fontconfig (fc-match) if not found in the config.
    Results are cached for improved performance.
    
    Args:
        font_name: Font family name (e.g., 'Arial', 'Pacifico', 'DejaVu Sans')
        style: Font style ('normal', 'bold', 'italic', 'bold italic')
        
    Returns:
        Path to font file if found, None otherwise
    """
    # Check cache first for performance
    if FONT_CACHE_AVAILABLE:
        cache = get_font_cache()
        cached_path = cache.get(font_name, style)
        if cached_path is not None:
            return cached_path
    
    # First, check the font configuration file
    font_config = load_font_config()
    
    if font_name in font_config:
        # Normalize style
        style_lower = style.lower()
        
        # Try to find exact style match
        if style_lower in font_config[font_name]:
            font_path = font_config[font_name][style_lower]
            
            # Make path absolute if it's relative
            if not os.path.isabs(font_path):
                font_path = os.path.join(base_path, font_path)
            
            # Verify the file exists
            if os.path.exists(font_path):
                # Cache the result
                if FONT_CACHE_AVAILABLE:
                    cache.put(font_name, style, font_path)
                return font_path
            else:
                print(f"  ⚠️ Warning: Font file not found in fonts.json: {font_path}")
        
        # If exact style not found but font exists in config, try 'normal' style
        if 'normal' in font_config[font_name] and style_lower != 'normal':
            font_path = font_config[font_name]['normal']
            
            # Make path absolute if it's relative
            if not os.path.isabs(font_path):
                font_path = os.path.join(base_path, font_path)
            
            # Verify the file exists
            if os.path.exists(font_path):
                # Cache the result
                if FONT_CACHE_AVAILABLE:
                    cache.put(font_name, style, font_path)
                return font_path
    
    # If not found in config, fall back to fontconfig (fc-match)
    try:
        # Build fc-match pattern with style
        pattern = font_name
        if 'bold' in style.lower() and 'italic' in style.lower():
            pattern = f"{font_name}:style=Bold Italic"
        elif 'bold' in style.lower():
            pattern = f"{font_name}:style=Bold"
        elif 'italic' in style.lower():
            pattern = f"{font_name}:style=Italic"
        
        # Use fc-match to find the font file
        result = subprocess.run(
            ['fc-match', '-f', '%{file}', pattern],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0 and result.stdout.strip():
            font_path = result.stdout.strip()
            # Verify the file exists
            if os.path.exists(font_path):
                # Cache the result
                if FONT_CACHE_AVAILABLE:
                    cache.put(font_name, style, font_path)
                return font_path
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError, OSError):
        # fc-match not available or failed, continue with fallback mechanism
        pass
    
    # Cache negative result (not found) to avoid repeated lookups
    if FONT_CACHE_AVAILABLE:
        cache.put(font_name, style, None)
    
    return None

def calculate_synthetic_bold_stroke(font_size):
    """Calculate stroke width for synthetic bold effect.
    
    Args:
        font_size: Size of the font in pixels
        
    Returns:
        Tuple of (stroke_width, stroke_fill) for use with PIL's draw.text()
    """
    stroke_width = max(1, int(font_size / SYNTHETIC_BOLD_STROKE_DIVISOR))
    return stroke_width

def format_text_config_for_display(text_config):
    """Extrait et formate la configuration du texte pour l'affichage dans la console.
    
    Args:
        text_config: Dictionnaire avec la configuration du texte
        
    Returns:
        Chaîne avec les détails de configuration formatés : (font:X, size:Y, color:Z, style:A, align:B)
    """
    font = text_config.get('font', 'Arial')
    size = text_config.get('size', 32)
    color = text_config.get('color', (0, 0, 0))
    style = text_config.get('style', 'normal')
    align = text_config.get('align', 'left')
    return f"(font:{font}, size:{size}, color:{color}, style:{style}, align:{align})"
def render_text_to_image(text_config, target_width, target_height):
    """Rend le texte sur une image en utilisant PIL/Pillow avec support multilingue et effets.
    
    Args:
        text_config: Dictionnaire avec la configuration du texte
        target_width: Largeur du canevas
        target_height: Hauteur du canevas
        
    Returns:
        Tableau numpy (format BGR) avec le texte rendu sur fond blanc
    """
    # 1. Extraction et Calcul de la Taille de Police
    text = text_config.get('text', '')
    font_name = text_config.get('font', 'Arial')
    explicit_size = text_config.get('size', None)

    # Initialisation temporaire des outils de dessin pour l'auto-ajustement
    img_temp = Image.new('RGB', (target_width, target_height), color='white')
    draw_temp = ImageDraw.Draw(img_temp)
    lines = text.split('\n')

    if explicit_size is not None:
        font_size = int(explicit_size)
    else:
        # Auto-ajustement de la taille
        margin_w = int(target_width * 0.10)
        margin_h = int(target_height * 0.10)
        fit_width = target_width - margin_w
        fit_height = target_height - margin_h
        font_size = min(fit_height, fit_width)
        
        while font_size > 8:
            temp_font = None
            # First try to resolve font using fontconfig
            font_path = resolve_font_path(font_name, 'normal')
            try:
                # Tente de charger la police avec la taille actuelle
                if font_path:
                    temp_font = ImageFont.truetype(font_path, font_size)
                else:
                    temp_font = ImageFont.truetype(font_name, font_size)
            except:
                # Utilise la police par défaut si la police spécifiée ne peut être chargée
                temp_font = ImageFont.load_default(size=font_size) # Petite correction: load_default peut prendre une taille
            
            # Calcul de la hauteur de ligne et de la hauteur totale
            try:
                # Utilise textbbox pour un calcul plus précis si disponible
                bbox = draw_temp.textbbox((0, 0), "Ay", font=temp_font)
                line_height = int((bbox[3] - bbox[1]) * text_config.get('line_height', 1.2))
            except:
                # Fallback pour le calcul de la hauteur de ligne
                line_height = int(font_size * text_config.get('line_height', 1.2))
                
            total_height = len(lines) * line_height
            
            # Calcul de la largeur maximale
            max_line_width = 0
            for line in lines:
                try:
                    bbox = draw_temp.textbbox((0, 0), line, font=temp_font)
                    line_width = bbox[2] - bbox[0]
                except:
                    line_width = len(line) * font_size // 2 # Estimation simple
                max_line_width = max(max_line_width, line_width)

            # Vérifie si le texte s'insère
            if total_height <= fit_height and max_line_width <= fit_width:
                break
            font_size -= 2
        
        # Si la taille est trop petite, force la taille par défaut
        if font_size <= 8 and explicit_size is None:
            font_size = 32 # Taille par défaut raisonnable si l'auto-fit a échoué

    # Autres configurations
    color = text_config.get('color', (0, 0, 0))
    style = text_config.get('style', 'normal')
    line_height_multiplier = text_config.get('line_height', 1.2)
    align = text_config.get('align', 'left')
    position = text_config.get('position', None)
    anchor_point = text_config.get('anchor_point', 'top-left')
    direction = text_config.get('direction', 'auto')
    vertical = text_config.get('vertical', False)
    text_effects = text_config.get('text_effects', {})
    font_fallbacks = text_config.get('font_fallbacks', [])
    
    # Conversion de couleur (tuple ou hex)
    if isinstance(color, list):
        color = tuple(color)
    if isinstance(color, str):
        if color.startswith('#'):
            color = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        else:
            color_map = {'black': (0, 0, 0), 'white': (255, 255, 255), 'red': (255, 0, 0), 'green': (0, 255, 0), 'blue': (0, 0, 255)}
            color = color_map.get(color.lower(), (0, 0, 0))
    
    # 2. Traitement RTL/BIDI
    processed_text = text
    if direction == 'rtl' or (direction == 'auto' and BIDI_SUPPORT):
        if BIDI_SUPPORT and direction != 'ltr':
            try:
                has_rtl = any('\u0590' <= char <= '\u08FF' or '\u200F' == char or '\uFB50' <= char <= '\uFEFF' for char in text)
                if has_rtl or direction == 'rtl':
                    reshaped_text = reshape(text)
                    processed_text = get_display(reshaped_text)
            except Exception as e:
                print(f"  ⚠️ Warning: Traitement RTL échoué: {e}")
                processed_text = text
    
    # 3. Création du Canevas
    img = Image.new('RGB', (target_width, target_height), color='white')
    draw = ImageDraw.Draw(img)
    
    # 4. Chargement de la Police
    font = None
    
    fonts_to_try = [(font_name, style)]
    for fallback_font in font_fallbacks:
        fonts_to_try.append((fallback_font, 'normal'))
    fonts_to_try.extend([("DejaVuSans", "normal"), ("Arial", "normal"), ("NotoSans", "normal")])
    
    # Track whether we need to apply synthetic styling
    synthetic_bold = False
    synthetic_italic = False
    loaded_style = None
    
    for font_name_try, font_style in fonts_to_try:
        if font is not None:
            break
        
        current_style = style if font_style == 'normal' else font_style
        
        # First, try to resolve font using fontconfig (fc-match)
        font_path = resolve_font_path(font_name_try, current_style)
        if font_path:
            try:
                font = ImageFont.truetype(font_path, font_size)
                loaded_style = current_style
                break
            except (OSError, IOError):
                # Font file not readable or invalid, try fallback
                pass
        
        # Fallback to direct font name attempts
        try:
            if 'bold' in current_style:
                variants = [f"{font_name_try} Bold", f"{font_name_try}-Bold", f"{font_name_try}bd"]
                if 'italic' in current_style:
                    variants.extend([f"{font_name_try} Bold Italic", f"{font_name_try}-BoldItalic", f"{font_name_try}bi"])
            elif 'italic' in current_style:
                variants = [f"{font_name_try} Italic", f"{font_name_try}-Italic", f"{font_name_try}i"]
            else:
                variants = []
                
            for font_variant in variants:
                try:
                    font = ImageFont.truetype(font_variant, font_size)
                    loaded_style = current_style
                    break
                except:
                    pass

            if font is None:
                font = ImageFont.truetype(font_name_try, font_size)
                # If we loaded a base font without style, mark as 'normal'
                loaded_style = 'normal'
        except:
            # Essai des chemins système communs (la logique originale est maintenue)
            common_fonts = [
                f"{font_name_try}.ttf", f"/usr/share/fonts/truetype/dejavu/{font_name_try}.ttf",
                f"/usr/share/fonts/truetype/liberation/Liberation{font_name_try}-Regular.ttf",
                f"C:\\Windows\\Fonts\\{font_name_try}.ttf"
            ]
            for font_path_try in common_fonts:
                try:
                    font = ImageFont.truetype(font_path_try, font_size)
                    loaded_style = 'normal'
                    break
                except:
                    pass
        
    # Fallback final à la police par défaut de PIL
    if font is None:
        try:
            # Utilise une taille pour le fallback si load_default l'accepte (dépend de la version de PIL)
            # Sinon, ImageFont.load_default() sans argument est la meilleure option
            font = ImageFont.load_default() 
        except:
            font = ImageFont.load_default()
    
    # Determine if we need to apply synthetic styling
    # If the requested style doesn't match what we loaded, apply synthetic effects
    if loaded_style is not None and loaded_style.lower() != style.lower():
        style_lower = style.lower()
        loaded_style_lower = loaded_style.lower()
        
        # Check if synthetic bold is needed
        if 'bold' in style_lower and 'bold' not in loaded_style_lower:
            synthetic_bold = True
        
        # Check if synthetic italic is needed
        if 'italic' in style_lower and 'italic' not in loaded_style_lower:
            synthetic_italic = True
    
    # 5. Calcul de l'Agencement
    lines = processed_text.split('\n')
    
    # Recalcul de la hauteur de ligne avec la police finale
    try:
        bbox = draw.textbbox((0, 0), "Ay", font=font)
        line_height = int((bbox[3] - bbox[1]) * line_height_multiplier)
    except:
        # Fallback pour ImageFont.load_default() qui peut ne pas supporter textbbox correctement
        line_height = int(font_size * line_height_multiplier) if font_size > 0 else 32
        
    total_height = len(lines) * line_height
    
    # Position Y de départ
    if position and 'y' in position:
        y = position['y']
        if anchor_point == 'center':
            y = y - total_height // 2
    else:
        y = (target_height - total_height) // 2
    
    # Calcul des largeurs de ligne pour l'alignement
    line_widths = []
    for line in lines:
        try:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
        except:
            line_width = len(line) * font_size // 2
        line_widths.append(line_width)
    
    max_line_width = max(line_widths) if line_widths else 0
    
    # 6. Dessin du Texte
    shadow = text_effects.get('shadow', None)
    outline = text_effects.get('outline', None)

    for line_idx, line in enumerate(lines):
        line_width = line_widths[line_idx]
        current_y = y
        
        # Détermination de la position X
        if position and 'x' in position:
            base_x = position['x']
            if anchor_point == 'center':
                base_x = base_x - max_line_width // 2
            
            if align == 'center':
                x = base_x + (max_line_width - line_width) // 2
            elif align == 'right':
                x = base_x + (max_line_width - line_width)
            else:
                x = base_x
        elif align == 'center':
            x = (target_width - line_width) // 2
        elif align == 'right':
            x = target_width - line_width - 20
        else:
            x = 20
        
        # Dessin des effets et du texte
        if vertical:
            # Logique du texte vertical (caractère par caractère)
            current_y = y
            
            # Determine stroke settings for synthetic bold (vertical text)
            stroke_w = 0
            stroke_f = None
            if synthetic_bold:
                stroke_w = calculate_synthetic_bold_stroke(font_size)
                stroke_f = color
            
            for char in line:
                # For vertical text, draw shadow and outline if configured
                if shadow:
                    offset = shadow.get('offset', (2, 2))
                    shadow_color = shadow.get('color', (128, 128, 128))
                    if isinstance(shadow_color, str) and shadow_color.startswith('#'):
                        shadow_color = tuple(int(shadow_color[i:i+2], 16) for i in (1, 3, 5))
                    draw.text((x + offset[0], current_y + offset[1]), char, fill=shadow_color, font=font,
                             stroke_width=stroke_w, stroke_fill=stroke_f)
                
                if outline:
                    width = outline.get('width', 1)
                    outline_color = outline.get('color', (0, 0, 0))
                    if isinstance(outline_color, str) and outline_color.startswith('#'):
                        outline_color = tuple(int(outline_color[i:i+2], 16) for i in (1, 3, 5))
                    for dx in range(-width, width + 1):
                        for dy in range(-width, width + 1):
                            if dx != 0 or dy != 0:
                                draw.text((x + dx, current_y + dy), char, fill=outline_color, font=font,
                                         stroke_width=stroke_w, stroke_fill=stroke_f)
                
                # Draw the main character
                draw.text((x, current_y), char, fill=color, font=font, 
                         stroke_width=stroke_w, stroke_fill=stroke_f)
                current_y += line_height
        else:
            # Logique du texte horizontal
            
            # Determine stroke settings for synthetic bold
            stroke_w = 0
            stroke_f = None
            if synthetic_bold:
                # Apply synthetic bold using stroke
                stroke_w = calculate_synthetic_bold_stroke(font_size)
                stroke_f = color
            
            # 1. Ombre
            if shadow:
                offset = shadow.get('offset', (2, 2))
                shadow_color = shadow.get('color', (128, 128, 128))
                if isinstance(shadow_color, str) and shadow_color.startswith('#'):
                    shadow_color = tuple(int(shadow_color[i:i+2], 16) for i in (1, 3, 5))
                draw.text((x + offset[0], y + offset[1]), line, fill=shadow_color, font=font, 
                         stroke_width=stroke_w, stroke_fill=stroke_f)
            
            # 2. Contour (Outline)
            if outline:
                width = outline.get('width', 1)
                outline_color = outline.get('color', (0, 0, 0))
                if isinstance(outline_color, str) and outline_color.startswith('#'):
                    outline_color = tuple(int(outline_color[i:i+2], 16) for i in (1, 3, 5))
                for dx in range(-width, width + 1):
                    for dy in range(-width, width + 1):
                        if dx != 0 or dy != 0:
                            draw.text((x + dx, y + dy), line, fill=outline_color, font=font,
                                     stroke_width=stroke_w, stroke_fill=stroke_f)
            
            # 3. Texte principal
            draw.text((x, y), line, fill=color, font=font, stroke_width=stroke_w, stroke_fill=stroke_f)
            y += line_height
    
    # 7. Apply synthetic italic transformation if needed
    if synthetic_italic:
        # Apply shear transformation for italic effect
        # Convert to numpy array for transformation
        img_array = np.array(img)
        
        # Use the configured shear angle for italic effect
        shear_factor = np.tan(np.radians(SYNTHETIC_ITALIC_SHEAR_ANGLE))
        
        # Create affine transformation matrix for shear
        # [1, shear, 0]
        # [0, 1,     0]
        height, width = img_array.shape[:2]
        
        # Calculate the new width after shearing
        new_width = width + int(abs(shear_factor * height))
        
        # Create transformation matrix
        M = np.float32([[1, shear_factor, 0], [0, 1, 0]])
        
        # Apply the transformation
        img_array = cv2.warpAffine(img_array, M, (new_width, height), 
                                    borderMode=cv2.BORDER_CONSTANT, 
                                    borderValue=(255, 255, 255))
        
        # Crop back to original width (centered) only if we expanded
        if new_width > width:
            start_x = (new_width - width) // 2
            # Ensure we don't crop beyond array bounds
            end_x = min(start_x + width, new_width)
            img_array = img_array[:, start_x:end_x]
            # If the crop resulted in a narrower image, pad it back to original width
            if img_array.shape[1] < width:
                pad_width = width - img_array.shape[1]
                padding = np.ones((height, pad_width, 3), dtype=np.uint8) * 255
                img_array = np.concatenate([img_array, padding], axis=1)
        
        # Convert back to PIL Image, then to BGR
        img = Image.fromarray(img_array)
    
    # 8. Conversion finale (RGB -> BGR)
    img_array = np.array(img)
    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    
    return img_bgr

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

# ---------------------------------------------------------------------
# Helper: rasterize an SVG to an RGBA numpy array (preserves colors)
# ---------------------------------------------------------------------
def _rasterize_svg(svg_path: str, width: int, height: int) -> np.ndarray:
    """Convert an SVG file to an RGBA image of the requested size."""
    png_bytes = cairosvg.svg2png(url=svg_path, output_width=width, output_height=height)
    img = cv2.imdecode(np.frombuffer(png_bytes, np.uint8), cv2.IMREAD_UNCHANGED)
    return img

# ---------------------------------------------------------------------
# Helper: draw progressive stroke of a polyline on a frame
# ---------------------------------------------------------------------
def _draw_progressive_stroke(frame: np.ndarray, points: list, progress: float,
                             color=(0, 0, 0), thickness: int = 2) -> np.ndarray:
    """Draw the portion of the path that has been traversed so far."""
    if not points:
        return frame
    total_segments = len(points) - 1
    if total_segments <= 0:
        return frame
    seg_idx = int(progress * total_segments)
    seg_idx = max(0, seg_idx)
    draw_pts = points[: seg_idx + 1]
    if len(draw_pts) < 2:
        return frame
    overlay = frame.copy()
    cv2.polylines(overlay, [np.int32(draw_pts)], isClosed=False,
                  color=color, thickness=thickness, lineType=cv2.LINE_AA)
    return overlay

# ---------------------------------------------------------------------
# Helper: composite an RGBA image onto a BGR canvas at given centre
# ---------------------------------------------------------------------
def _composite_rgba(canvas: np.ndarray, rgba: np.ndarray,
                   centre_x: int, centre_y: int) -> np.ndarray:
    """Alpha‑blend ``rgba`` onto ``canvas`` centred at (centre_x, centre_y)."""
    h, w = rgba.shape[:2]
    x = int(centre_x - w / 2)
    y = int(centre_y - h / 2)

    x1_obj = max(0, -x)
    y1_obj = max(0, -y)
    x2_obj = min(w, canvas.shape[1] - x)
    y2_obj = min(h, canvas.shape[0] - y)

    x1_can = max(0, x)
    y1_can = max(0, y)
    x2_can = min(canvas.shape[1], x + w)
    y2_can = min(canvas.shape[0], y + h)

    if x2_obj <= x1_obj or y2_obj <= y1_obj:
        return canvas

    result = canvas.copy()
    obj_rgb = rgba[y1_obj:y2_obj, x1_obj:x2_obj, :3]
    alpha = rgba[y1_obj:y2_obj, x1_obj:x2_obj, 3:4].astype(float) / 255.0
    bg = result[y1_can:y2_can, x1_can:x2_can]
    blended = (obj_rgb * alpha + bg * (1 - alpha)).astype(np.uint8)
    result[y1_can:y2_can, x1_can:x2_can] = blended
    return result
    
    # Extract configuration
    shape_type = shape_config.get('shape', 'circle')
    color = parse_color(shape_config.get('color', (0, 0, 0)))
    fill_color = shape_config.get('fill_color', None)
    if fill_color:
        fill_color = parse_color(fill_color)
    stroke_width = shape_config.get('stroke_width', 2)
    position_raw = shape_config.get('position', {'x': target_width // 2, 'y': target_height // 2})
    # Normalize position to handle string values like "center"
    position = normalize_position(position_raw, target_width, target_height)
    size = shape_config.get('size', 100)
    
    # Extract position
    x = int(position.get('x', target_width // 2))
    y = int(position.get('y', target_height // 2))
    
    # Draw based on shape type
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
            # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]
            if isinstance(points[0], dict):
                # Split into separate path segments at pen_up markers
                # This handles SVG paths with multiple disconnected subpaths correctly
                segments = []
                current_segment = []
                for p in points:
                    # Add point to current segment
                    current_segment.append([p['x'], p['y']])
                    
                    if p.get('pen_up', False):
                        # End current segment (this point is the last in this segment)
                        if current_segment:
                            segments.append(current_segment)
                        current_segment = []
                # Add final segment
                if current_segment:
                    segments.append(current_segment)
                
                # Draw each segment separately
                for segment in segments:
                    if len(segment) > 0:
                        pts = np.array(segment, np.int32)
                        pts = pts.reshape((-1, 1, 2))
                        if fill_color:
                            cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
                        cv2.polylines(img, [pts], False, color, stroke_width, cv2.LINE_AA)  # False = don't close path
            else:
                # Already in 2D array format - single continuous polygon
                pts = np.array(points, np.int32)
                pts = pts.reshape((-1, 1, 2))
                if fill_color:
                    cv2.fillPoly(img, [pts], fill_color, cv2.LINE_AA)
                cv2.polylines(img, [pts], True, color, stroke_width, cv2.LINE_AA)
    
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
            cv2.fillPoly(img, [arrow_pts], fill_color, cv2.LINE_AA)
        cv2.line(img, pt2, p1, color, stroke_width, cv2.LINE_AA)
        cv2.line(img, pt2, p2, color, stroke_width, cv2.LINE_AA)
        
        # Draw main line (shaft) AFTER head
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
    result = canvas.copy()
    
    if progress <= 0:
        return result
    
    # Extract configuration
    start = arrow_config.get('start', [100, 100])
    end = arrow_config.get('end', [700, 100])
    color = arrow_config.get('color', (0, 0, 0))
    fill_color = arrow_config.get('fill_color', None)
    stroke_width = arrow_config.get('stroke_width', 2)
    arrow_size = arrow_config.get('arrow_size', 20)
    
    # Convert hex color to BGR if needed
    def hex_to_bgr(hex_color):
        if isinstance(hex_color, str) and hex_color.startswith('#'):
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (1, 3, 5))
            return (rgb[2], rgb[1], rgb[0])  # Convert RGB to BGR
        elif isinstance(hex_color, (list, tuple)) and len(hex_color) == 3:
            return (hex_color[2], hex_color[1], hex_color[0])  # Convert RGB to BGR
        return hex_color
    
    color = hex_to_bgr(color)
    if fill_color:
        fill_color = hex_to_bgr(fill_color)
    
    # Calculate current position based on progress
    pt1 = (int(start[0]), int(start[1]))
    current_x = start[0] + progress * (end[0] - start[0])
    current_y = start[1] + progress * (end[1] - start[1])
    pt_current = (int(current_x), int(current_y))
    
    # Draw the shaft from start to current position
    cv2.line(result, pt1, pt_current, color, stroke_width, cv2.LINE_AA)
    
    # If we're at least 80% complete, start drawing the arrow head
    if progress >= 0.8:
        # Calculate arrow head progress (from 0.8 to 1.0 maps to 0 to 1)
        head_progress = (progress - 0.8) / 0.2
        
        pt2 = (int(end[0]), int(end[1]))
        
        # Calculate arrow head angle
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
        
        # Draw arrow head with progressive appearance
        if head_progress < 0.5:
            # Draw first line of arrow head
            line_progress = head_progress / 0.5
            p1_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p1[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p1[1]))
            )
            cv2.line(result, pt2, p1_partial, color, stroke_width, cv2.LINE_AA)
        else:
            # First line fully drawn
            cv2.line(result, pt2, p1, color, stroke_width, cv2.LINE_AA)
            
            # Draw second line of arrow head
            line_progress = (head_progress - 0.5) / 0.5
            p2_partial = (
                int(pt2[0] + (1 - line_progress) * (pt2[0] - p2[0])),
                int(pt2[1] + (1 - line_progress) * (pt2[1] - p2[1]))
            )
            cv2.line(result, pt2, p2_partial, color, stroke_width, cv2.LINE_AA)
            
            # Fill arrow head if fill color is specified and lines are complete
            if fill_color and line_progress >= 1.0:
                arrow_pts = np.array([pt2, p1, p2], np.int32)
                arrow_pts = arrow_pts.reshape((-1, 1, 2))
                cv2.fillPoly(result, [arrow_pts], fill_color, cv2.LINE_AA)
    
    return result


def extract_character_paths(text, font_path, font_size):
    """
    Extract vector paths from font characters.
    
    Args:
        text: Text to extract paths for
        font_path: Path to TTF/OTF font file
        font_size: Font size in points
        
    Returns:
        List of character path data with drawing commands
    """
    try:
        font = TTFont(font_path)
        glyf_table = font['glyf'] if 'glyf' in font else None
        cmap = font.getBestCmap()
        
        if not glyf_table or not cmap:
            return None
            
        char_paths = []
        
        for char in text:
            if char in ['\n', ' ', '\t']:
                char_paths.append({'char': char, 'paths': [], 'is_space': True})
                continue
                
            char_code = ord(char)
            if char_code not in cmap:
                continue
                
            glyph_name = cmap[char_code]
            glyph = glyf_table[glyph_name]
            
            # Use RecordingPen to capture drawing commands
            pen = RecordingPen()
            glyph.draw(pen, glyf_table)
            
            char_paths.append({
                'char': char,
                'paths': pen.value,
                'is_space': False
            })
        
        return char_paths
    except Exception as e:
        print(f"  ⚠️ Could not extract paths from font: {e}")
        return None


def convert_glyph_paths_to_points(char_paths, font_size, text_config, target_width, target_height):
    """
    Convert font glyph paths to screen coordinates for drawing.
    
    Args:
        char_paths: Character path data from extract_character_paths
        font_size: Font size in pixels
        text_config: Text configuration with position, align, etc.
        target_width: Canvas width
        target_height: Canvas height
        
    Returns:
        Tuple of (drawing_segments, char_boundaries)
        - drawing_segments: List of drawing segments (sequences of points)
        - char_boundaries: List of segment indices where each character ends
    """
    drawing_segments = []
    char_boundaries = []  # Track segment indices where characters end
    
    # Get text configuration
    text = text_config.get('text', '')
    align = text_config.get('align', 'left')
    position = text_config.get('position', None)
    line_height_multiplier = text_config.get('line_height', 1.2)
    
    # Scale factor from font units to pixels
    scale = font_size / 1000.0  # Typical font unit is 1000 per em
    
    # Split text into lines
    lines = text.split('\n')
    
    # Calculate starting position
    line_height = int(font_size * line_height_multiplier)
    total_height = len(lines) * line_height
    
    if position and 'y' in position:
        start_y = position['y']
    else:
        start_y = (target_height - total_height) // 2
    
    # Process each line
    current_y = start_y
    line_char_idx = 0
    
    for line_idx, line in enumerate(lines):
        if not line.strip():
            current_y += line_height
            line_char_idx += len(line) + 1  # +1 for newline
            continue
        
        # Get characters for this line
        line_chars = char_paths[line_char_idx:line_char_idx + len(line)]
        
        # Calculate line width for alignment
        line_width_estimate = len(line) * font_size * 0.6  # Rough estimate
        
        if position and 'x' in position:
            # ABSOLUTE POSITIONING: position.x is always the left edge of the text bounding box
            # Alignment does not affect the position anchor point
            line_x = position['x']
            # Note: alignment could be used to affect multi-line text alignment within the bounding box
            # but for now we treat position as absolute top-left corner
        elif align == 'center':
            line_x = (target_width - line_width_estimate) // 2
        elif align == 'right':
            line_x = target_width - line_width_estimate - 20
        else:  # left
            line_x = 20
        
        current_x = line_x
        
        # Process each character in the line
        for char_data in line_chars:
            if char_data.get('is_space', False):
                if char_data['char'] == ' ':
                    current_x += font_size * 0.3
                    # Mark space as character boundary
                    char_boundaries.append(len(drawing_segments))
                continue
                
            paths = char_data.get('paths', [])
            char_segments = []
            
            current_segment = []
            for command_type, coords in paths:
                if command_type == 'moveTo':
                    if current_segment:
                        char_segments.append(current_segment)
                        current_segment = []
                    point = coords[0]
                    x, y = point
                    screen_x = int(current_x + x * scale)
                    screen_y = int(current_y + (font_size - y * scale))
                    current_segment.append((screen_x, screen_y))
                    
                elif command_type == 'lineTo':
                    point = coords[0]
                    x, y = point
                    screen_x = int(current_x + x * scale)
                    screen_y = int(current_y + (font_size - y * scale))
                    current_segment.append((screen_x, screen_y))
                    
                elif command_type == 'qCurveTo':
                    for point in coords:
                        if isinstance(point, tuple) and len(point) == 2:
                            x, y = point
                            screen_x = int(current_x + x * scale)
                            screen_y = int(current_y + (font_size - y * scale))
                            current_segment.append((screen_x, screen_y))
                            
                elif command_type == 'closePath':
                    if current_segment and len(current_segment) > 1:
                        char_segments.append(current_segment)
                        current_segment = []
            
            if current_segment:
                char_segments.append(current_segment)
                
            drawing_segments.extend(char_segments)
            
            # Mark where this character ends
            char_boundaries.append(len(drawing_segments))
            
            # Advance x for next character
            if char_segments:
                max_x = max(pt[0] for seg in char_segments for pt in seg)
                current_x = max_x + int(font_size * 0.05)
            else:
                current_x += font_size * 0.5
        
        current_y += line_height
        line_char_idx += len(line) + 1  # +1 for newline
    
    return drawing_segments, char_boundaries




def calculate_path_length(points):
    """
    Calculate total length of a path defined by points.
    
    Args:
        points: List of (x, y) tuples
    
    Returns:
        Total path length in pixels
    """
    if len(points) < 2:
        return 0.0
    
    total_length = 0.0
    for i in range(len(points) - 1):
        dx = points[i + 1][0] - points[i][0]
        dy = points[i + 1][1] - points[i][1]
        total_length += math.sqrt(dx * dx + dy * dy)
    
    return total_length



# ---------------------------------------------------
# Path Smoothing Helpers
# ---------------------------------------------------

def _angle_between(p1, p2, p3):
    """Compute angle between three points (in degrees)."""
    # Handle both dicts and tuples/lists
    x1, y1 = (p1['x'], p1['y']) if isinstance(p1, dict) else (p1[0], p1[1])
    x2, y2 = (p2['x'], p2['y']) if isinstance(p2, dict) else (p2[0], p2[1])
    x3, y3 = (p3['x'], p3['y']) if isinstance(p3, dict) else (p3[0], p3[1])
    
    # vectors p1->p2 and p2->p3
    v1 = (x2 - x1, y2 - y1)
    v2 = (x3 - x2, y3 - y2)
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    norm1 = (v1[0]**2 + v1[1]**2) ** 0.5
    norm2 = (v2[0]**2 + v2[1]**2) ** 0.5
    if norm1 == 0 or norm2 == 0:
        return 0.0
    cos_theta = max(-1.0, min(1.0, dot / (norm1 * norm2)))
    return math.degrees(math.acos(cos_theta))

def _chaikin_smooth(pts, iterations=2):
    """Apply Chaikin corner-cutting smoothing."""
    for _ in range(iterations):
        new_pts = []
        n = len(pts)
        if n < 2:
            return pts
        
        # Helper to get coords
        def get_coords(p):
            return (p['x'], p['y']) if isinstance(p, dict) else (p[0], p[1])
            
        p0_coords = get_coords(pts[0])
        new_pts.append(p0_coords)  # keep first point
        
        for i in range(n - 1):
            p0 = get_coords(pts[i])
            p1 = get_coords(pts[i + 1])
            
            q = (0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1])
            r = (0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1])
            new_pts.extend([q, r])
            
        pn_coords = get_coords(pts[-1])
        new_pts.append(pn_coords)  # keep last point
        pts = new_pts
    return pts

def _auto_smooth_path(pts, angle_threshold=150, iterations=2):
    """Automatically smooth path when sharp corners are present."""
    if len(pts) < 3:
        return pts
        
    # Detect any angle larger than threshold (i.e., very sharp turn)
    for i in range(1, len(pts) - 1):
        ang = _angle_between(pts[i - 1], pts[i], pts[i + 1])
        if ang > angle_threshold:
            # Apply Chaikin smoothing to the whole path
            return _chaikin_smooth(pts, iterations=iterations)
    return pts

def _smooth_path_config(path_config, angle_threshold=150, iterations=2):
    """Smooth a path_config list (list of dicts with pen_up) handling segments."""
    if not path_config:
        return path_config
    
    # Check if it's a list of dicts or list of tuples
    is_dict = isinstance(path_config[0], dict)
    if not is_dict:
        # Assume simple list of points, just smooth it
        return _auto_smooth_path(path_config, angle_threshold, iterations)
    
    # It's a list of dicts, likely with pen_up
    new_path_config = []
    current_segment = []
    
    for pt in path_config:
        current_segment.append((pt['x'], pt['y']))
        if pt.get('pen_up', False):
            # End of segment, smooth it
            if len(current_segment) > 2:
                smoothed_segment = _auto_smooth_path(current_segment, angle_threshold, iterations)
            else:
                smoothed_segment = current_segment
            
            # Add to new config
            for i, p in enumerate(smoothed_segment):
                new_pt = {'x': int(p[0]), 'y': int(p[1]), 'pen_up': False}
                # Preserve pen_up for the last point of the segment
                if i == len(smoothed_segment) - 1:
                    new_pt['pen_up'] = True
                new_path_config.append(new_pt)
            
            current_segment = []
            
    # Handle remaining segment if any
    if current_segment:
        if len(current_segment) > 2:
            smoothed_segment = _auto_smooth_path(current_segment, angle_threshold, iterations)
        else:
            smoothed_segment = current_segment
        
        for i, p in enumerate(smoothed_segment):
            new_pt = {'x': int(p[0]), 'y': int(p[1]), 'pen_up': False}
            if i == len(smoothed_segment) - 1:
                 new_pt['pen_up'] = True # Assume last point is pen up
            new_path_config.append(new_pt)
            
    return new_path_config


def get_point_on_path(points, progress, easing='linear'):
    # Existing implementation unchanged
    # ---------------------------------------------------
    # Helpers moved to module level: _angle_between, _chaikin_smooth, _auto_smooth_path
    # ---------------------------------------------------

    """
    Get position and tangent angle at a specific progress along a path.
    
    Args:
        points: List of (x, y) tuples defining the path
        progress: Progress along path from 0.0 to 1.0
        easing: Easing function name to apply to progress
    
    Returns:
        Tuple of (x, y, angle_degrees) or None if path is invalid
    """
    if not points or len(points) < 2:
        return None
    
    # Apply easing to progress
    eased_progress = easing_function(progress, easing)
    eased_progress = max(0.0, min(1.0, eased_progress))
    
    # Calculate total path length
    total_length = calculate_path_length(points)
    if total_length == 0:
        # Path has no length, return first point
        return (points[0][0], points[0][1], 0.0)
    
    # Find target position along path
    target_length = total_length * eased_progress
    current_length = 0.0
    
    # Handle start/end cases
    if eased_progress <= 0.0:
        dx = points[1][0] - points[0][0]
        dy = points[1][1] - points[0][1]
        angle = math.atan2(dy, dx) * 180 / math.pi
        return (points[0][0], points[0][1], angle)
    
    if eased_progress >= 1.0:
        dx = points[-1][0] - points[-2][0]
        dy = points[-1][1] - points[-2][1]
        angle = math.atan2(dy, dx) * 180 / math.pi
        return (points[-1][0], points[-1][1], angle)
    
    # Find the segment containing the target position
    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]
        
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        segment_length = math.sqrt(dx * dx + dy * dy)
        
        if current_length + segment_length >= target_length:
            # Found the segment
            if segment_length > 0:
                local_progress = (target_length - current_length) / segment_length
                
                # Interpolate position
                x = p1[0] + dx * local_progress
                y = p1[1] + dy * local_progress
                
                # Calculate tangent angle
                angle = math.atan2(dy, dx) * 180 / math.pi
                
                return (x, y, angle)
            else:
                # Degenerate segment, return position without angle change
                return (p1[0], p1[1], 0.0)
        
        current_length += segment_length
    
    # Fallback to last point
    dx = points[-1][0] - points[-2][0]
    dy = points[-1][1] - points[-2][1]
    angle = math.atan2(dy, dx) * 180 / math.pi
    return (points[-1][0], points[-1][1], angle)


def rotate_image_around_center(image, angle):
    """
    Rotate an image around its center.
    
    Args:
        image: Image to rotate (numpy array)
        angle: Rotation angle in degrees (counter-clockwise)
    
    Returns:
        Rotated image
    """
    if image is None or angle == 0:
        return image
    
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    # Get rotation matrix
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    # Calculate new bounding box size to fit rotated image
    abs_cos = abs(rotation_matrix[0, 0])
    abs_sin = abs(rotation_matrix[0, 1])
    
    new_w = int(h * abs_sin + w * abs_cos)
    new_h = int(h * abs_cos + w * abs_sin)
    
    # Adjust rotation matrix for new center
    rotation_matrix[0, 2] += (new_w / 2) - center[0]
    rotation_matrix[1, 2] += (new_h / 2) - center[1]
    
    # Rotate with transparent background
    if image.shape[2] == 4:  # BGRA
        rotated = cv2.warpAffine(image, rotation_matrix, (new_w, new_h), 
                                  borderMode=cv2.BORDER_CONSTANT,
                                  borderValue=(255, 255, 255, 0))
    else:  # BGR
        rotated = cv2.warpAffine(image, rotation_matrix, (new_w, new_h),
                                  borderMode=cv2.BORDER_CONSTANT,
                                  borderValue=(255, 255, 255))
    
    return rotated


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
            eraser, eraser_mask_inv, eraser_ht, eraser_wd,
            text_config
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
                cv2.line(variables.drawn_frame, pt1, pt2, (255, 255, 255), 2, cv2.LINE_AA)
            else:
                # Get color from original image at this location
                try:
                    color = variables.img[pt1[1], pt1[0]].tolist()
                except:
                    color = [0, 0, 0]
                cv2.line(variables.drawn_frame, pt1, pt2, color, 2, cv2.LINE_AA)
            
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
                
                # Update last hand position for exit animations
                variables.last_hand_x = hand_coord_x
                variables.last_hand_y = hand_coord_y
        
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
        content_mask = get_content_mask(variables.img, 250)  # CACHING: Use cached mask computation
        # Apply the colored image only where there is content
        variables.drawn_frame[content_mask] = variables.img[content_mask]


def euc_dist(arr1, point):
    """Calcule la distance euclidienne entre un tableau de points (arr1) et un seul point."""
    square_sub = (arr1 - point) ** 2
    return np.sqrt(np.sum(square_sub, axis=1))

def preprocess_image(img, variables):
    """Redimensionne, convertit en niveaux de gris et seuille l'image source."""
    img_ht, img_wd = img.shape[0], img.shape[1]
    img = cv2.resize(img, (variables.resize_wd, variables.resize_ht), interpolation=cv2.INTER_LANCZOS4)
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Égalisation de l'histogramme de couleur (CLAHE) - cl1 n'est pas utilisé directement plus tard
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(3, 3))
    cl1 = clahe.apply(img_gray)

    # Use a simple threshold for better detection of filled text
    # This captures all pixels that are not white (< TEXT_THRESHOLD)
    # For text layers, this works better than adaptive threshold
    _, img_thresh = cv2.threshold(img_gray, TEXT_THRESHOLD, 255, cv2.THRESH_BINARY)
    
    # For images with more complex content, fall back to adaptive threshold
    # Check if image is mostly white (likely a text layer)
    white_ratio = np.sum(img_gray > TEXT_THRESHOLD) / (img_gray.shape[0] * img_gray.shape[1])
    if white_ratio < WHITE_RATIO_THRESHOLD:  # Less than threshold - use adaptive threshold for complex images
        img_thresh = cv2.adaptiveThreshold(
            img_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 10
        )

    # Ajout des éléments requis à l'objet variables
    variables.img_ht = img_ht
    variables.img_wd = img_wd
    variables.img_gray = img_gray
    variables.img_thresh = img_thresh
    variables.img = img
    return variables


def preprocess_hand_image(hand_path, hand_mask_path, variables):
    """Charge et pré-traite l'image de la main et son masque."""
    hand = cv2.imread(hand_path)
    hand_mask = cv2.imread(hand_mask_path, cv2.IMREAD_GRAYSCALE)

    top_left, bottom_right = get_extreme_coordinates(hand_mask)
    hand = hand[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    hand_mask = hand_mask[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    hand_mask_inv = 255 - hand_mask

    # Standardisation des masques de main
    hand_mask = hand_mask / 255
    hand_mask_inv = hand_mask_inv / 255

    # Rendre le fond de la main noir
    hand_bg_ind = np.where(hand_mask == 0)
    hand[hand_bg_ind] = [0, 0, 0]

    # Obtention des dimensions de l'image et de la main
    hand_ht, hand_wd = hand.shape[0], hand.shape[1]

    variables.hand_ht = hand_ht
    variables.hand_wd = hand_wd
    variables.hand = hand
    variables.hand_mask = hand_mask
    variables.hand_mask_inv = hand_mask_inv
    return variables


def load_hand_from_paths(hand_path, hand_mask_path):
    """Load and preprocess hand image from given paths and return hand data.

    Returns:
        tuple: (hand, hand_mask, hand_mask_inv, hand_ht, hand_wd)
    """
    try:
        hand = cv2.imread(hand_path)
        hand_mask = cv2.imread(hand_mask_path, cv2.IMREAD_GRAYSCALE)
    except Exception:
        return (None, None, None, 0, 0)

    if hand is None or hand_mask is None:
        return (None, None, None, 0, 0)

    # Crop to bounding box defined by mask
    top_left, bottom_right = get_extreme_coordinates(hand_mask)
    hand = hand[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    hand_mask = hand_mask[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]

    hand_mask_inv = 255 - hand_mask

    # Normalize masks to 0..1 float
    hand_mask = hand_mask / 255.0
    hand_mask_inv = hand_mask_inv / 255.0

    # Premultiply hand by mask to soften edges and remove background
    # This replaces the hard cutoff and handles anti-aliasing correctly
    hand_mask_3ch = np.stack([hand_mask] * 3, axis=2)
    hand = (hand * hand_mask_3ch).astype(np.uint8)

    hand_ht, hand_wd = hand.shape[0], hand.shape[1]
    return (hand, hand_mask, hand_mask_inv, hand_ht, hand_wd)


def load_gesture_hand(gesture_type, images_path='data/images'):
    """Load gesture-specific hand image if available, otherwise return None.
    
    Args:
        gesture_type: Type of gesture (e.g., 'click', 'pinch', 'grasp')
        images_path: Base path to images directory
        
    Returns:
        tuple: (hand, hand_mask, hand_mask_inv, hand_ht, hand_wd) or (None, None, None, 0, 0)
    """
    gestures_dir = os.path.join(images_path, 'gestures')
    
    # Mapping of gesture types to hand file prefixes
    gesture_map = {
        'click': 'hand_click',
        'pinch': 'hand_pinch',
        'grasp': 'hand_grasp',
        'pull_down': 'hand_pull',
        'hand_from_bottom': 'hand_open',
        'push_diagonal': 'hand_open',
        'push_horizontally': 'hand_open',
        'shaking_finger': 'hand_open',
        'hook': 'hand_open',
        'hand_gun': 'hand_gun',
        'hand_heart': 'hand_heart',
        'open_hand': 'hand_open',
        'extend': 'hand_grasp'
    }
    
    prefix = gesture_map.get(gesture_type)
    if not prefix:
        return (None, None, None, 0, 0)
    
    # Find the hand file with this prefix
    if not os.path.exists(gestures_dir):
        return (None, None, None, 0, 0)
    
    files = os.listdir(gestures_dir)
    hand_file = None
    mask_file = None
    
    for f in files:
        if f.startswith(prefix) and f.endswith('.png') and '_mask' not in f:
            hand_file = os.path.join(gestures_dir, f)
        elif f.startswith(prefix) and f.endswith('_mask.png'):
            mask_file = os.path.join(gestures_dir, f)
    
    if not hand_file or not mask_file:
        return (None, None, None, 0, 0)
    
    # Use the existing load_hand_from_paths function
    return load_hand_from_paths(hand_file, mask_file)


def get_extreme_coordinates(mask):
    """Trouve les coordonnées minimales et maximales des pixels blancs (255) dans un masque."""
    indices = np.where(mask == 255)
    # Extraire les coordonnées x et y des pixels.
    x = indices[1]
    y = indices[0]

    # Trouver les coordonnées x et y minimales et maximales.
    topleft = (np.min(x), np.min(y))
    bottomright = (np.max(x), np.max(y))

    return topleft, bottomright


def easing_function(progress, easing_type='linear'):
    """Apply easing function to progress value (0.0 to 1.0).
    
    Args:
        progress: Value between 0.0 and 1.0
        easing_type: Type of easing function
            - 'linear': No easing
            - 'ease_in': Slow start
            - 'ease_out': Slow end (recommended for camera movements)
            - 'ease_in_out': Slow start and end
            - 'ease_in_cubic': Stronger slow start
            - 'ease_out_cubic': Stronger slow end
            - 'bounce_in': Bouncing effect at start
            - 'bounce_out': Bouncing effect at end
            - 'bounce_in_out': Bouncing effect at both ends
            - 'elastic_in': Elastic effect at start
            - 'elastic_out': Elastic effect at end
            - 'elastic_in_out': Elastic effect at both ends
            - 'back_in': Slight overshoot at start
            - 'back_out': Slight overshoot at end
            - 'back_in_out': Overshoot at both ends
    
    Returns:
        Eased progress value between 0.0 and 1.0
    """
    if easing_type == 'linear':
        return progress
    elif easing_type == 'ease_in':
        # Quadratic ease in
        return progress * progress
    elif easing_type == 'ease_out':
        # Quadratic ease out
        return progress * (2 - progress)
    elif easing_type == 'ease_in_out':
        # Quadratic ease in-out
        if progress < 0.5:
            return 2 * progress * progress
        else:
            return -1 + (4 - 2 * progress) * progress
    elif easing_type == 'ease_in_cubic':
        # Cubic ease in
        return progress * progress * progress
    elif easing_type == 'ease_out_cubic':
        # Cubic ease out
        p = progress - 1
        return p * p * p + 1
    elif easing_type == 'bounce_out':
        # Bounce effect at end
        if progress < (1 / 2.75):
            return 7.5625 * progress * progress
        elif progress < (2 / 2.75):
            progress -= (1.5 / 2.75)
            return 7.5625 * progress * progress + 0.75
        elif progress < (2.5 / 2.75):
            progress -= (2.25 / 2.75)
            return 7.5625 * progress * progress + 0.9375
        else:
            progress -= (2.625 / 2.75)
            return 7.5625 * progress * progress + 0.984375
    elif easing_type == 'bounce_in':
        # Bounce effect at start - direct implementation to avoid recursion
        inv_progress = 1 - progress
        if inv_progress < (1 / 2.75):
            return 1 - (7.5625 * inv_progress * inv_progress)
        elif inv_progress < (2 / 2.75):
            inv_progress -= (1.5 / 2.75)
            return 1 - (7.5625 * inv_progress * inv_progress + 0.75)
        elif inv_progress < (2.5 / 2.75):
            inv_progress -= (2.25 / 2.75)
            return 1 - (7.5625 * inv_progress * inv_progress + 0.9375)
        else:
            inv_progress -= (2.625 / 2.75)
            return 1 - (7.5625 * inv_progress * inv_progress + 0.984375)
    elif easing_type == 'bounce_in_out':
        # Bounce effect at both ends - direct implementation
        if progress < 0.5:
            # First half: bounce in
            inv_progress = 1 - (progress * 2)
            if inv_progress < (1 / 2.75):
                return 0.5 * (1 - (7.5625 * inv_progress * inv_progress))
            elif inv_progress < (2 / 2.75):
                inv_progress -= (1.5 / 2.75)
                return 0.5 * (1 - (7.5625 * inv_progress * inv_progress + 0.75))
            elif inv_progress < (2.5 / 2.75):
                inv_progress -= (2.25 / 2.75)
                return 0.5 * (1 - (7.5625 * inv_progress * inv_progress + 0.9375))
            else:
                inv_progress -= (2.625 / 2.75)
                return 0.5 * (1 - (7.5625 * inv_progress * inv_progress + 0.984375))
        else:
            # Second half: bounce out
            p = progress * 2 - 1
            if p < (1 / 2.75):
                return 0.5 + 0.5 * (7.5625 * p * p)
            elif p < (2 / 2.75):
                p -= (1.5 / 2.75)
                return 0.5 + 0.5 * (7.5625 * p * p + 0.75)
            elif p < (2.5 / 2.75):
                p -= (2.25 / 2.75)
                return 0.5 + 0.5 * (7.5625 * p * p + 0.9375)
            else:
                p -= (2.625 / 2.75)
                return 0.5 + 0.5 * (7.5625 * p * p + 0.984375)
    elif easing_type == 'elastic_out':
        # Elastic effect at end
        if progress == 0 or progress == 1:
            return progress
        p = 0.3
        s = p / 4
        return math.pow(2, -10 * progress) * math.sin((progress - s) * (2 * math.pi) / p) + 1
    elif easing_type == 'elastic_in':
        # Elastic effect at start
        if progress == 0 or progress == 1:
            return progress
        p = 0.3
        s = p / 4
        progress -= 1
        return -(math.pow(2, 10 * progress) * math.sin((progress - s) * (2 * math.pi) / p))
    elif easing_type == 'elastic_in_out':
        # Elastic effect at both ends
        if progress == 0 or progress == 1:
            return progress
        progress *= 2
        p = 0.45
        s = p / 4
        if progress < 1:
            progress -= 1
            return -0.5 * (math.pow(2, 10 * progress) * math.sin((progress - s) * (2 * math.pi) / p))
        progress -= 1
        return math.pow(2, -10 * progress) * math.sin((progress - s) * (2 * math.pi) / p) * 0.5 + 1
    elif easing_type == 'back_in':
        # Back ease in with overshoot
        s = 1.70158
        return progress * progress * ((s + 1) * progress - s)
    elif easing_type == 'back_out':
        # Back ease out with overshoot
        s = 1.70158
        progress -= 1
        return progress * progress * ((s + 1) * progress + s) + 1
    elif easing_type == 'back_in_out':
        # Back ease in-out with overshoot
        s = 1.70158 * 1.525
        progress *= 2
        if progress < 1:
            return 0.5 * (progress * progress * ((s + 1) * progress - s))
        progress -= 2
        return 0.5 * (progress * progress * ((s + 1) * progress + s) + 2)
    else:
        return progress


def calculate_parallax_offset(camera_position, parallax_depth, canvas_width, canvas_height):
    """
    Calculate position offset based on parallax depth.
    
    Args:
        camera_position: Dict with 'x' and 'y' (0.0-1.0)
        parallax_depth: Depth value (0.0 = background, 1.0 = foreground)
        canvas_width: Width of the canvas
        canvas_height: Height of the canvas
    
    Returns:
        Tuple of (offset_x, offset_y) in pixels
    """
    # Default camera position is center (0.5, 0.5)
    # When camera moves, layers at different depths move differently
    
    # Calculate camera deviation from center
    cam_x = camera_position.get('x', 0.5)
    cam_y = camera_position.get('y', 0.5)
    
    # Deviation from center (0 at center, -0.5 to +0.5)
    deviation_x = cam_x - 0.5
    deviation_y = cam_y - 0.5
    
    # Parallax multiplier: lower depth = less movement
    # depth 1.0 = no parallax offset (moves with camera)
    # depth 0.0 = maximum parallax offset (doesn't move with camera)
    parallax_factor = 1.0 - parallax_depth
    
    # Calculate offset in pixels
    # Negative because we want background to move opposite to camera
    offset_x = -deviation_x * canvas_width * parallax_factor
    offset_y = -deviation_y * canvas_height * parallax_factor
    
    return int(offset_x), int(offset_y)


def apply_camera_transform(frame, camera_config, frame_width, frame_height, camera_size=None, parallax_depth=1.0):
    """Apply camera zoom and position transformations to a frame.
    
    Args:
        frame: Input frame (numpy array)
        camera_config: Dictionary with camera settings (zoom, position, size)
        frame_width: Target frame width
        frame_height: Target frame height
        camera_size: Optional dict with 'width' and 'height' for camera viewport size
        parallax_depth: Depth value for parallax effect (0.0-1.0, default 1.0)
    
    Returns:
        Transformed frame
    """
    if camera_config is None:
        return frame
    
    zoom = camera_config.get('zoom', 1.0)
    position = camera_config.get('position', {'x': 0.5, 'y': 0.5})
    
    # Apply parallax depth to zoom (closer layers zoom more)
    effective_zoom = 1.0 + (zoom - 1.0) * parallax_depth
    
    # Get camera size if specified (for advanced camera system)
    if camera_size is None:
        camera_size = camera_config.get('size', None)
    
    h, w = frame.shape[:2]
    
    # Calculate the viewport size (what the camera sees)
    if camera_size:
        # Use specified camera size
        viewport_w = int(camera_size.get('width', w))
        viewport_h = int(camera_size.get('height', h))
    else:
        # Calculate based on effective zoom (with parallax)
        viewport_w = int(w / effective_zoom)
        viewport_h = int(h / effective_zoom)
    
    # Calculate center position with parallax adjustment
    # Lower depth layers move less with camera position changes
    parallax_pos_x = 0.5 + (position['x'] - 0.5) * parallax_depth
    parallax_pos_y = 0.5 + (position['y'] - 0.5) * parallax_depth
    
    center_x = int(w * parallax_pos_x)
    center_y = int(h * parallax_pos_y)
    
    # Calculate crop region
    x1 = max(0, center_x - viewport_w // 2)
    y1 = max(0, center_y - viewport_h // 2)
    x2 = min(w, x1 + viewport_w)
    y2 = min(h, y1 + viewport_h)
    
    # Adjust if we hit boundaries
    if x2 - x1 < viewport_w:
        x1 = max(0, x2 - viewport_w)
    if y2 - y1 < viewport_h:
        y1 = max(0, y2 - viewport_h)
    
    # Crop and resize to target dimensions
    cropped = frame[y1:y2, x1:x2]
    
    # If no zoom/size change and cropped matches target, return as is
    if cropped.shape[:2] == (frame_height, frame_width):
        return cropped
    
    zoomed = cv2.resize(cropped, (frame_width, frame_height), interpolation=cv2.INTER_LANCZOS4)
    
    return zoomed


def generate_camera_sequence_frames(base_frame, cameras, frame_rate, target_width, target_height):
    """Generate frames for a sequence of camera movements.
    
    Args:
        base_frame: The base frame to apply cameras to
        cameras: List of camera configurations, each with:
            - size: dict with width, height (optional, uses aspect ratio by default)
            - zoom: zoom level (default 1.0)
            - position: dict with x, y (0.0-1.0, default 0.5, 0.5)
            - duration: how long to hold this camera view in seconds
            - transition_duration: time to transition from previous camera (default 0)
            - easing: easing function type for transition (default 'ease_out')
        frame_rate: Video frame rate
        target_width: Output frame width
        target_height: Output frame height
    
    Returns:
        List of frames for the entire camera sequence
    """
    if not cameras or len(cameras) == 0:
        return [base_frame]
    
    all_frames = []
    prev_camera = None
    
    for camera_idx, camera in enumerate(cameras):
        # Extract camera parameters
        camera_zoom = camera.get('zoom', 1.0)
        camera_pos_raw = camera.get('position', {'x': 0.5, 'y': 0.5})
        
        # Normalize camera position to dict format (handle both list [x, y] and dict {'x': x, 'y': y})
        if isinstance(camera_pos_raw, list):
            if len(camera_pos_raw) >= 2:
                camera_pos = {'x': camera_pos_raw[0], 'y': camera_pos_raw[1]}
            else:
                camera_pos = {'x': 0.5, 'y': 0.5}  # Default to center if list is invalid
        else:
            camera_pos = camera_pos_raw
        
        camera_size = camera.get('size', None)
        duration = camera.get('duration', 2.0)
        transition_duration = camera.get('transition_duration', 0)
        easing = camera.get('easing', 'ease_out')
        
        # Calculate frame counts
        hold_frames = int(frame_rate * duration)
        transition_frames = int(frame_rate * transition_duration) if prev_camera and transition_duration > 0 else 0
        
        print(f"    📷 Camera {camera_idx + 1}: zoom={camera_zoom:.2f}, pos=({camera_pos['x']:.2f}, {camera_pos['y']:.2f}), duration={duration}s")
        if transition_frames > 0:
            print(f"       Transition: {transition_duration}s with {easing} easing")
        
        # Generate transition frames from previous camera to current
        if prev_camera and transition_frames > 0:
            prev_zoom = prev_camera.get('zoom', 1.0)
            prev_pos = prev_camera.get('position', {'x': 0.5, 'y': 0.5})
            prev_size = prev_camera.get('size', None)
            
            for i in range(transition_frames):
                progress = i / max(1, transition_frames - 1) if transition_frames > 1 else 1.0
                eased_progress = easing_function(progress, easing)
                
                # Interpolate camera parameters
                current_zoom = prev_zoom + (camera_zoom - prev_zoom) * eased_progress
                current_pos = {
                    'x': prev_pos['x'] + (camera_pos['x'] - prev_pos['x']) * eased_progress,
                    'y': prev_pos['y'] + (camera_pos['y'] - prev_pos['y']) * eased_progress
                }
                
                # Interpolate size if both cameras have size specified
                current_size = None
                if prev_size and camera_size:
                    current_size = {
                        'width': prev_size['width'] + (camera_size['width'] - prev_size['width']) * eased_progress,
                        'height': prev_size['height'] + (camera_size['height'] - prev_size['height']) * eased_progress
                    }
                elif camera_size:
                    current_size = camera_size
                
                # Apply camera transform
                interpolated_camera = {
                    'zoom': current_zoom,
                    'position': current_pos,
                    'size': current_size
                }
                
                frame = apply_camera_transform(
                    base_frame.copy(),
                    interpolated_camera,
                    target_width,
                    target_height,
                    current_size
                )
                all_frames.append(frame)
        
        # Generate hold frames at current camera position
        camera_config = {
            'zoom': camera_zoom,
            'position': camera_pos,
            'size': camera_size
        }
        
        for i in range(hold_frames):
            frame = apply_camera_transform(
                base_frame.copy(),
                camera_config,
                target_width,
                target_height,
                camera_size
            )
            all_frames.append(frame)
        
        prev_camera = camera
    
    return all_frames


def apply_post_animation_effect(frames_list, effect_config, frame_rate, target_width, target_height):
    """Apply post-animation effects like zoom-in or zoom-out.
    
    Args:
        frames_list: List of frames to apply effect to
        effect_config: Dictionary with effect settings (type, duration, etc.)
        frame_rate: Video frame rate
        target_width: Target frame width
        target_height: Target frame height
    
    Returns:
        List of frames with effect applied
    """
    if not effect_config or len(frames_list) == 0:
        return frames_list
    
    effect_type = effect_config.get('type', 'none')
    duration = effect_config.get('duration', 1.0)
    start_zoom = effect_config.get('start_zoom', 1.0)
    end_zoom = effect_config.get('end_zoom', 1.5)
    
    if effect_type == 'none':
        return frames_list
    
    effect_frames = int(frame_rate * duration)
    if effect_frames <= 0:
        return frames_list
    
    # Take the last frame as base
    base_frame = frames_list[-1].copy()
    effect_frames_list = []
    
    for i in range(effect_frames):
        progress = i / max(1, effect_frames - 1)
        
        if effect_type == 'zoom_in':
            current_zoom = start_zoom + (end_zoom - start_zoom) * progress
        elif effect_type == 'zoom_out':
            current_zoom = end_zoom - (end_zoom - start_zoom) * progress
        else:
            effect_frames_list.append(base_frame.copy())
            continue
        
        # Apply zoom
        camera_config = {
            'zoom': current_zoom,
            'position': effect_config.get('focus_position', {'x': 0.5, 'y': 0.5})
        }
        
        transformed = apply_camera_transform(base_frame, camera_config, target_width, target_height)
        effect_frames_list.append(transformed)
    
    return frames_list + effect_frames_list


def draw_hand_on_img(
    drawing,
    hand,
    drawing_coord_x,
    drawing_coord_y,
    hand_mask_inv,
    hand_ht,
    hand_wd,
    img_ht,
    img_wd,
):
    """Dessine (superpose) l'image de la main sur l'image 'drawing' aux coordonnées données.
    
    La main est positionnée de manière à ce que la pointe du stylo (située à environ 56% 
    depuis le bord gauche et 100% depuis le haut de l'image de la main) s'aligne avec les 
    coordonnées de dessin données. Cela garantit que le stylo suit correctement le tracé SVG.
    """
    # Apply pen tip offset to position the pen tip at the drawing coordinates
    # The pen tip is located at approximately (56% from left, 100% from top) of the hand image
    pen_tip_offset_x = int(hand_wd * HAND_PEN_TIP_OFFSET_X_RATIO)
    pen_tip_offset_y = int(hand_ht * HAND_PEN_TIP_OFFSET_Y_RATIO)
    
    # Adjust coordinates so the pen tip aligns with the drawing point
    adjusted_coord_x = drawing_coord_x - pen_tip_offset_x
    adjusted_coord_y = drawing_coord_y - pen_tip_offset_y
    
    # CACHE OPTIMIZATION: Use cached crop calculations if available
    if CACHE_AVAILABLE:
        cache = get_cache()
        crop_info = cache.get_hand_crop(
            hand, hand_mask_inv,
            adjusted_coord_x, adjusted_coord_y,
            hand_ht, hand_wd, img_ht, img_wd
        )
        hand_cropped = crop_info['hand_crop']
        hand_mask_inv_cropped = crop_info['mask_crop']
        y_slice = crop_info['y_slice']
        x_slice = crop_info['x_slice']
    else:
        # Fallback: compute without cache
        # Calculate intersection with image bounds
        # Handle negative coordinates (off-screen left/top)
        x_start = max(0, adjusted_coord_x)
        y_start = max(0, adjusted_coord_y)
        
        # Handle off-screen right/bottom
        x_end = min(img_wd, adjusted_coord_x + hand_wd)
        y_end = min(img_ht, adjusted_coord_y + hand_ht)
        
        # Check if there is any overlap
        if x_end <= x_start or y_end <= y_start:
            return drawing
            
        # Calculate crop coordinates within the hand image
        hand_x_start = x_start - adjusted_coord_x
        hand_y_start = y_start - adjusted_coord_y
        hand_x_end = hand_x_start + (x_end - x_start)
        hand_y_end = hand_y_start + (y_end - y_start)
        
        hand_cropped = hand[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
        hand_mask_inv_cropped = hand_mask_inv[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
        y_slice = slice(y_start, y_end)
        x_slice = slice(x_start, x_end)

    # CACHE OPTIMIZATION: Use cached 3-channel mask if available
    if CACHE_AVAILABLE:
        hand_mask_inv_3ch = cache.get_mask_3ch(hand_mask_inv_cropped)
    else:
        hand_mask_inv_3ch = np.stack([hand_mask_inv_cropped] * 3, axis=2)
    
    # Vectorized masking and addition (single operation)
    drawing[y_slice, x_slice] = (
        drawing[y_slice, x_slice] * hand_mask_inv_3ch + hand_cropped
    )
    return drawing


def preprocess_eraser_image(eraser_path, eraser_mask_path):
    """Load and pre-process the eraser image and its mask."""
    eraser = cv2.imread(eraser_path)
    eraser_mask = cv2.imread(eraser_mask_path, cv2.IMREAD_GRAYSCALE)
    
    if eraser is None or eraser_mask is None:
        # Create default eraser if images don't exist
        print("⚠️ Eraser images not found, using default hand")
        return None, None, None, None, 0, 0
    
    top_left, bottom_right = get_extreme_coordinates(eraser_mask)
    eraser = eraser[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    eraser_mask = eraser_mask[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    eraser_mask_inv = 255 - eraser_mask
    
    # Standardize eraser masks
    eraser_mask = eraser_mask / 255
    eraser_mask_inv = eraser_mask_inv / 255
    
    # Make eraser background black
    eraser_bg_ind = np.where(eraser_mask == 0)
    eraser[eraser_bg_ind] = [0, 0, 0]
    
    # Get eraser dimensions
    eraser_ht, eraser_wd = eraser.shape[0], eraser.shape[1]
    
    return eraser, eraser_mask, eraser_mask_inv, eraser_bg_ind, eraser_ht, eraser_wd


def draw_eraser_on_img(
    drawing,
    eraser,
    drawing_coord_x,
    drawing_coord_y,
    eraser_mask_inv,
    eraser_ht,
    eraser_wd,
    img_ht,
    img_wd,
):
    """Draw (overlay) the eraser image on the 'drawing' image at given coordinates."""
    # CACHE OPTIMIZATION: Use cached crop calculations
    if CACHE_AVAILABLE:
        cache = get_cache()
        crop_info = cache.get_hand_crop(
            eraser, eraser_mask_inv,
            drawing_coord_x, drawing_coord_y,
            eraser_ht, eraser_wd, img_ht, img_wd
        )
        eraser_cropped = crop_info['hand_crop']
        eraser_mask_inv_cropped = crop_info['mask_crop']
        y_slice = crop_info['y_slice']
        x_slice = crop_info['x_slice']
    else:
        # Fallback without cache
        remaining_ht = img_ht - drawing_coord_y
        remaining_wd = img_wd - drawing_coord_x
        crop_eraser_ht = min(remaining_ht, eraser_ht)
        crop_eraser_wd = min(remaining_wd, eraser_wd)
        eraser_cropped = eraser[:crop_eraser_ht, :crop_eraser_wd]
        eraser_mask_inv_cropped = eraser_mask_inv[:crop_eraser_ht, :crop_eraser_wd]
        y_slice = slice(drawing_coord_y, drawing_coord_y + crop_eraser_ht)
        x_slice = slice(drawing_coord_x, drawing_coord_x + crop_eraser_wd)

    # CACHE OPTIMIZATION: Use cached 3-channel mask
    if CACHE_AVAILABLE:
        eraser_mask_inv_3ch = cache.get_mask_3ch(eraser_mask_inv_cropped)
    else:
        eraser_mask_inv_3ch = np.stack([eraser_mask_inv_cropped] * 3, axis=2)
    
    # Vectorized operation
    drawing[y_slice, x_slice] = (
        drawing[y_slice, x_slice] * eraser_mask_inv_3ch + eraser_cropped
    )
    return drawing


def apply_push_animation_with_hand(frame, animation_config, frame_index, total_frames, frame_rate, hand, hand_mask_inv, hand_ht, hand_wd):
    """Apply push animation with hand overlay to a frame.
    
    Args:
        frame: The frame to animate (numpy array)
        animation_config: Dict with animation parameters (type, duration, etc.)
        frame_index: Current frame index in the animation
        total_frames: Total number of frames in the animation
        frame_rate: Frame rate of the video
        hand: Hand image (numpy array)
        hand_mask_inv: Inverted hand mask (numpy array)
        hand_ht: Hand height
        hand_wd: Hand width
        
    Returns:
        tuple: (Animated frame with hand overlay, (hand_x, hand_y))
    """
    if not animation_config or not animation_config.get('type', '').startswith('push_from_'):
        # Nothing to do for non-push animation
        return frame, (0, 0)
    
    anim_type = animation_config.get('type', 'push_from_left')
    
    # Determine hand style (real vs mask)
    # Can be specified via 'hand_style' property or suffix in type (e.g. push_from_left_mask)
    hand_style = animation_config.get('hand_style', 'real')
    
    direction_raw = anim_type.replace('push_from_', '')
    direction = direction_raw
    
    if '_mask' in direction:
        hand_style = 'mask'
        direction = direction.replace('_mask', '')
    elif '_real' in direction:
        hand_style = 'real'
        direction = direction.replace('_real', '')
        
    duration = animation_config.get('duration', 1.0)
    # Get easing from config, default to 'ease_out' for natural push feel
    easing_type = animation_config.get('easing', 'ease_out')
    anim_frames = int(duration * frame_rate)
    
    if frame_index >= anim_frames:
        return frame, (0, 0)
    
    # Apply easing for natural motion
    raw_progress = frame_index / anim_frames
    progress = easing_function(raw_progress, easing_type)
    
    # Apply hand scaling if specified
    hand_scale = animation_config.get('hand_scale', 1.0)
    if hand_scale != 1.0 and hand is not None:
        new_hand_wd = int(hand_wd * hand_scale)
        new_hand_ht = int(hand_ht * hand_scale)
        if new_hand_wd > 0 and new_hand_ht > 0:
            hand = cv2.resize(hand, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_mask_inv = cv2.resize(hand_mask_inv, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_wd = new_hand_wd
            hand_ht = new_hand_ht

    h, w = frame.shape[:2]
    result = np.ones_like(frame) * 255
    
    # Detect content bounding box to position hand correctly
    # Find non-white pixels (content)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    content_mask = gray < 250  # Non-white pixels
    
    if np.any(content_mask):
        # Find bounding box of content
        ys, xs = np.where(content_mask)
        content_y1, content_y2 = ys.min(), ys.max()
        content_x1, content_x2 = xs.min(), xs.max()
        content_h = content_y2 - content_y1
        content_w = content_x2 - content_x1
        content_center_y = (content_y1 + content_y2) // 2
        content_center_x = (content_x1 + content_x2) // 2
    else:
        # No content found, use full frame
        content_y1, content_y2 = 0, h
        content_x1, content_x2 = 0, w
        content_h, content_w = h, w
        content_center_y, content_center_x = h // 2, w // 2
    
    # Calculate object position based on eased progress
    if direction == 'left':
        # Push from left side - element slides in from left (moves Right)
        # offset represents the visible width
        offset = int(w * progress)
        if offset > 0:
            result[:, :offset] = frame[:, w-offset:]
        # Position hand centered on the content
        # Hand moves with the content: start at (final_x - w) and end at final_x
        final_hand_x = content_center_x - int(hand_wd / 2)
        hand_x = final_hand_x - (w - offset)
        hand_y = content_center_y - int(hand_ht / 2)
    elif direction == 'right':
        # Push from right side - element slides in from right (moves Left)
        offset = int(w * progress)
        if offset > 0:
            result[:, w-offset:] = frame[:, :offset]
        # Position hand centered on the content
        # Hand moves with the content: start at (final_x + w) and end at final_x
        final_hand_x = content_center_x - int(hand_wd / 2)
        hand_x = final_hand_x + (w - offset)
        hand_y = content_center_y - int(hand_ht / 2)
    elif direction == 'top':
        # Push from top - element slides in from top (moves Down)
        offset = int(h * progress)
        if offset > 0:
            result[:offset, :] = frame[h-offset:, :]
        # Position hand centered on the content
        # Hand moves with the content: start at (final_y - h) and end at final_y
        hand_x = content_center_x - int(hand_wd / 2)
        final_hand_y = content_center_y - int(hand_ht / 2)
        hand_y = final_hand_y - (h - offset)
    elif direction == 'bottom':
        # Push from bottom - element slides in from bottom (moves Up)
        offset = int(h * progress)
        if offset > 0:
            result[h-offset:, :] = frame[:offset, :]
        # Position hand centered on the content
        # Hand moves with the content: start at (final_y + h) and end at final_y
        hand_x = content_center_x - int(hand_wd / 2)
        final_hand_y = content_center_y - int(hand_ht / 2)
        hand_y = final_hand_y + (h - offset)
    else:
        # Default to left if direction not recognized
        offset = int(w * progress)
        if offset > 0:
            result[:, :offset] = frame[:, w-offset:]
        final_hand_x = content_center_x - int(hand_wd / 2)
        hand_x = final_hand_x - (w - offset)
        hand_y = content_center_y - int(hand_ht / 2)
    
    # Prepare hand image based on style
    if hand_style == 'mask':
        # Create black silhouette
        # hand is already black background. We want the hand part to be black too.
        # So just all zeros.
        hand_to_draw = np.zeros_like(hand)
    else:
        # Real hand image
        hand_to_draw = hand

    # Draw hand on the result frame
    if hand is not None and hand_mask_inv is not None:
        result = draw_hand_on_img(
            result, hand_to_draw, hand_x, hand_y,
            hand_mask_inv, hand_ht, hand_wd,
            h, w
        )
    
    # Return both the animated frame and the final hand position
    return result, (hand_x, hand_y)


def apply_gesture_entrance_animation(frame, animation_config, frame_index, total_frames, frame_rate,
                                     hand, hand_mask_inv, hand_ht, hand_wd, canvas_w, canvas_h):
    """Apply gesture-based entrance animations (click, pinch, pull_down, etc.) with hand overlay.
    
    Args:
        frame: The frame to animate (numpy array)
        animation_config: Dict with animation parameters (type, duration, etc.)
        frame_index: Current frame index in the animation
        total_frames: Total number of frames in the animation
        frame_rate: Frame rate of the video
        hand: Hand image (numpy array) - fallback if gesture hand not found
        hand_mask_inv: Inverted hand mask (numpy array) - fallback
        hand_ht: Hand height - fallback
        hand_wd: Hand width - fallback
        canvas_w: Canvas width
        canvas_h: Canvas height
        
    Returns:
        tuple: (Animated frame with hand overlay, (hand_x, hand_y))
    """
    anim_type = animation_config.get('type', 'none')
    
    if frame_index >= total_frames:
        return frame, (-1, -1)
    
    # Try to load gesture-specific hand
    gesture_hand, gesture_mask, gesture_mask_inv, gesture_ht, gesture_wd = load_gesture_hand(anim_type)
    
    # Use gesture-specific hand if available, otherwise fall back to default
    if gesture_hand is not None:
        hand = gesture_hand
        hand_mask_inv = gesture_mask_inv
        hand_ht = gesture_ht
        hand_wd = gesture_wd
        
        # Scale down gesture hands (they are too large)
        # Use a smaller scale for gesture hands compared to default hand
        scale_factor = animation_config.get('hand_scale', 0.4)  # Default 40% of original size
        new_wd = int(hand_wd * scale_factor)
        new_ht = int(hand_ht * scale_factor)
        
        if new_wd > 0 and new_ht > 0:
            hand = cv2.resize(hand, (new_wd, new_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_mask_inv = cv2.resize(hand_mask_inv, (new_wd, new_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_wd = new_wd
            hand_ht = new_ht
    
    # Calculate progress with easing
    raw_progress = frame_index / total_frames
    easing_type = animation_config.get('easing', 'ease_in_out')
    progress = easing_function(raw_progress, easing_type)
    
    h, w = frame.shape[:2]
    result = np.ones_like(frame) * 255
    
    # Detect content bounding box
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    content_mask = gray < 250
    
    if np.any(content_mask):
        ys, xs = np.where(content_mask)
        content_y1, content_y2 = ys.min(), ys.max()
        content_x1, content_x2 = xs.min(), xs.max()
        content_h = content_y2 - content_y1
        content_w = content_x2 - content_x1
        content_center_y = (content_y1 + content_y2) // 2
        content_center_x = (content_x1 + content_x2) // 2
    else:
        content_y1, content_y2 = 0, h
        content_x1, content_x2 = 0, w
        content_h, content_w = h, w
        content_center_y, content_center_x = h // 2, w // 2
    
    hand_x, hand_y = -1, -1
    
    # --- CLICK ---
    if anim_type == 'click':
        # Phase 1 (0-0.3): Hand moves in from bottom
        # Phase 2 (0.3-0.7): Hand clicks and layer appears
        # Phase 3 (0.7-1.0): Hand moves out
        
        if progress < 0.3:
            # Move hand in from bottom
            p = progress / 0.3
            start_y = h + hand_ht
            # Position hand to point at top-left corner of content
            target_y = content_y1 - hand_ht
            hand_x = content_x1 - hand_wd // 4  # Slightly to the left of corner
            hand_y = int(start_y + (target_y - start_y) * p)
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
        elif progress < 0.7:
            # Click and show layer - hand positioned at top-left corner
            p = (progress - 0.3) / 0.4
            hand_x = content_x1 - hand_wd // 4
            hand_y = content_y1 - hand_ht
            # Fade in the layer
            alpha = p
            result = cv2.addWeighted(result, 1 - alpha, frame, alpha, 0).astype(np.uint8)
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
        else:
            # Hand moves out, layer fully visible
            p = (progress - 0.7) / 0.3
            start_y = content_y1 - hand_ht
            target_y = h + hand_ht
            hand_x = content_x1 - hand_wd // 4
            hand_y = int(start_y + (target_y - start_y) * p)
            result = frame.copy()
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- PINCH / GRASP ---
    elif anim_type in ['pinch', 'grasp']:
        # Hand moves in from bottom for pinch (pinching from below), top for grasp
        if anim_type == 'pinch':
            # Pinch: hand comes from bottom
            if progress < 0.4:
                # Move in from bottom
                p = progress / 0.4
                start_y = h + hand_ht
                # Position hand below content
                target_y = content_center_y + content_h // 2 + hand_ht // 2
                hand_x = content_center_x - hand_wd // 2
                hand_y = int(start_y + (target_y - start_y) * p)
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
            elif progress < 0.7:
                # Release/place with scale
                p = (progress - 0.4) / 0.3
                scale = 0.5 + 0.5 * p
                layer_scaled_w = int(content_w * scale)
                layer_scaled_h = int(content_h * scale)
                if layer_scaled_w > 0 and layer_scaled_h > 0:
                    content_region = frame[content_y1:content_y2, content_x1:content_x2]
                    scaled = cv2.resize(content_region, (layer_scaled_w, layer_scaled_h), interpolation=cv2.INTER_LANCZOS4)
                    
                    # Center the scaled content
                    offset_x = content_center_x - layer_scaled_w // 2
                    offset_y = content_center_y - layer_scaled_h // 2
                    
                    if offset_y >= 0 and offset_x >= 0 and offset_y + layer_scaled_h <= h and offset_x + layer_scaled_w <= w:
                        result[offset_y:offset_y+layer_scaled_h, offset_x:offset_x+layer_scaled_w] = scaled
                
                # Hand stays below content during placement
                hand_x = content_center_x - hand_wd // 2
                hand_y = content_center_y + content_h // 2 + hand_ht // 2
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
            else:
                # Hand moves out downwards
                p = (progress - 0.7) / 0.3
                start_y = content_center_y + content_h // 2 + hand_ht // 2
                target_y = h + hand_ht
                hand_x = content_center_x - hand_wd // 2
                hand_y = int(start_y + (target_y - start_y) * p)
                result = frame.copy()
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
        else:
            # Grasp: hand comes from top (original behavior)
            if progress < 0.4:
                # Move in from top
                p = progress / 0.4
                start_y = -hand_ht
                # Position hand above content
                target_y = content_center_y - content_h // 2 - hand_ht // 2
                hand_x = content_center_x - hand_wd // 2
                hand_y = int(start_y + (target_y - start_y) * p)
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
            elif progress < 0.7:
                # Release/place with scale
                p = (progress - 0.4) / 0.3
                scale = 0.5 + 0.5 * p
                layer_scaled_w = int(content_w * scale)
                layer_scaled_h = int(content_h * scale)
                if layer_scaled_w > 0 and layer_scaled_h > 0:
                    content_region = frame[content_y1:content_y2, content_x1:content_x2]
                    scaled = cv2.resize(content_region, (layer_scaled_w, layer_scaled_h), interpolation=cv2.INTER_LANCZOS4)
                    
                    # Center the scaled content
                    offset_x = content_center_x - layer_scaled_w // 2
                    offset_y = content_center_y - layer_scaled_h // 2
                    
                    if offset_y >= 0 and offset_x >= 0 and offset_y + layer_scaled_h <= h and offset_x + layer_scaled_w <= w:
                        result[offset_y:offset_y+layer_scaled_h, offset_x:offset_x+layer_scaled_w] = scaled
                
                # Hand stays above content during placement
                hand_x = content_center_x - hand_wd // 2
                hand_y = content_center_y - content_h // 2 - hand_ht // 2
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
            else:
                # Hand moves out upwards
                p = (progress - 0.7) / 0.3
                start_y = content_center_y - content_h // 2 - hand_ht // 2
                target_y = -hand_ht
                hand_x = content_center_x - hand_wd // 2
                hand_y = int(start_y + (target_y - start_y) * p)
                result = frame.copy()
                result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- PULL DOWN ---
    elif anim_type == 'pull_down':
        # Hand pulls layer down from top
        start_y = -content_h
        curr_y = int(start_y + (content_y1 - start_y) * progress)
        
        # Copy layer at current position
        if curr_y + content_h > 0 and curr_y < h:
            src_y1 = max(0, -curr_y)
            src_y2 = min(content_h, h - curr_y)
            dst_y1 = max(0, curr_y)
            dst_y2 = min(h, curr_y + content_h)
            
            if dst_y2 > dst_y1 and src_y2 > src_y1:
                result[dst_y1:dst_y2, content_x1:content_x2] = frame[content_y1+src_y1:content_y1+src_y2, content_x1:content_x2]
        
        # Hand at bottom of layer
        hand_x = content_center_x - hand_wd // 2
        hand_y = curr_y + content_h - hand_ht // 4
        result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- HAND FROM BOTTOM ---
    elif anim_type == 'hand_from_bottom':
        # Hand pushes up from bottom
        start_y = h
        curr_y = int(start_y + (content_y1 - start_y) * progress)
        
        # Gradually reveal layer from bottom
        if curr_y < h:
            visible_height = min(content_h, h - curr_y)
            if visible_height > 0:
                result[curr_y:curr_y+visible_height, content_x1:content_x2] = frame[content_y1:content_y1+visible_height, content_x1:content_x2]
        
        hand_x = content_center_x - hand_wd // 2
        hand_y = curr_y + content_h
        result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- PUSH DIAGONAL ---
    elif anim_type == 'push_diagonal':
        # Push diagonally from top-left
        offset = int(min(w, h) * progress)
        
        # Shift content diagonally
        for y in range(h):
            for x in range(w):
                src_x = x + (w - offset)
                src_y = y + (h - offset)
                if 0 <= src_x < w and 0 <= src_y < h:
                    result[y, x] = frame[src_y, src_x]
        
        hand_x = content_center_x - hand_wd // 2 + (w - offset)
        hand_y = content_center_y - hand_ht // 2 + (h - offset)
        result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- PUSH HORIZONTALLY ---
    elif anim_type == 'push_horizontally':
        # Similar to push_from_left but centered
        offset = int(w * progress)
        if offset > 0:
            result[:, :offset] = frame[:, w-offset:]
        
        hand_x = content_center_x - hand_wd // 2 - (w - offset)
        hand_y = content_center_y - hand_ht // 2
        result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- SHAKING FINGER / HOOK / HAND GUN / HAND HEART / OPEN HAND ---
    # For gesture-specific animations, use similar pattern with unique motions
    elif anim_type in ['shaking_finger', 'hook', 'hand_gun', 'hand_heart', 'open_hand']:
        # Simple reveal with hand gesture
        # Phase 1: Gesture moves in
        # Phase 2: Layer fades in
        # Phase 3: Gesture moves out
        
        if progress < 0.3:
            p = progress / 0.3
            start_x = -hand_wd
            hand_x = int(start_x + (content_center_x - start_x) * p)
            hand_y = content_center_y - hand_ht // 2
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
        elif progress < 0.7:
            p = (progress - 0.3) / 0.4
            alpha = p
            result = cv2.addWeighted(result, 1 - alpha, frame, alpha, 0).astype(np.uint8)
            hand_x = content_center_x - hand_wd // 2
            hand_y = content_center_y - hand_ht // 2
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
        else:
            p = (progress - 0.7) / 0.3
            target_x = w + hand_wd
            start_x = content_center_x
            hand_x = int(start_x + (target_x - start_x) * p)
            hand_y = content_center_y - hand_ht // 2
            result = frame.copy()
            result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    # --- EXTEND ---
    elif anim_type == 'extend':
        # Layer extends/stretches into place
        scale = progress
        if scale > 0:
            layer_scaled_w = int(content_w * scale)
            layer_scaled_h = int(content_h * scale)
            if layer_scaled_w > 0 and layer_scaled_h > 0:
                content_region = frame[content_y1:content_y2, content_x1:content_x2]
                scaled = cv2.resize(content_region, (layer_scaled_w, layer_scaled_h), interpolation=cv2.INTER_LANCZOS4)
                
                offset_x = content_center_x - layer_scaled_w // 2
                offset_y = content_center_y - layer_scaled_h // 2
                
                if offset_y >= 0 and offset_x >= 0 and offset_y + layer_scaled_h <= h and offset_x + layer_scaled_w <= w:
                    result[offset_y:offset_y+layer_scaled_h, offset_x:offset_x+layer_scaled_w] = scaled
        
        hand_x = content_center_x + int(content_w * scale / 2)
        hand_y = content_center_y
        result = draw_hand_on_img(result, hand, hand_x, hand_y, hand_mask_inv, hand_ht, hand_wd, h, w)
    
    else:
        # Fallback: simple fade
        result = cv2.addWeighted(result, 1 - progress, frame, progress, 0).astype(np.uint8)
        hand_x, hand_y = -1, -1
    
    return result, (hand_x, hand_y)


def apply_crossfade(current_frame, previous_frame, progress, easing='linear'):
    """
    Apply crossfade blending between two frames.
    
    Args:
        current_frame: The frame being faded in (numpy array)
        previous_frame: The frame being faded out (numpy array)
        progress: Blend progress from 0.0 (all previous) to 1.0 (all current)
        easing: Easing function name for the blend
    
    Returns:
        Blended frame (numpy array)
    """
    if current_frame is None or previous_frame is None:
        return current_frame if current_frame is not None else previous_frame
    
    # Ensure both frames have same dimensions
    h1, w1 = current_frame.shape[:2]
    h2, w2 = previous_frame.shape[:2]
    
    if (h1, w1) != (h2, w2):
        # Resize previous frame to match current
        previous_frame = cv2.resize(previous_frame, (w1, h1), interpolation=cv2.INTER_LANCZOS4)
    
    # Apply easing to progress
    eased_progress = easing_function(progress, easing)
    
    # Clamp progress
    alpha = max(0.0, min(1.0, eased_progress))
    
    # Blend frames using weighted addition
    # current_frame gets alpha weight, previous_frame gets (1-alpha) weight
    blended = cv2.addWeighted(
        current_frame, alpha,
        previous_frame, 1.0 - alpha,
        0
    ).astype(np.uint8)
    
    return blended





def apply_entrance_animation(frame, animation_config, frame_index, total_frames, frame_rate):
    """Apply entrance animation to a frame.
    
    Args:
        frame: The frame to animate (numpy array)
        animation_config: Dict with animation parameters (type, duration, etc.)
        frame_index: Current frame index in the animation
        total_frames: Total number of frames in the animation
        frame_rate: Frame rate of the video
        
    Returns:
        Animated frame
    """
    if not animation_config or animation_config.get('type') == 'none':
        return frame
    
    anim_type = animation_config.get('type', 'fade_in')
    # Improved default duration: 1.0s instead of 0.5s for smoother, less aggressive animations
    # Note: This is backward compatible - configs with explicit 'duration' values will use those values
    duration = animation_config.get('duration', 1.0)
    anim_frames = int(duration * frame_rate)
    
    if frame_index >= anim_frames:
        return frame
    
    # Use raw progress for calculations
    raw_progress = frame_index / anim_frames
    # Apply ease_in_out for smoother motion (creates natural acceleration/deceleration)
    # Note: Linear animations (pop, appear) are handled separately and don't use this easing
    # For push animations, use ease_out to match the hand animation
    if anim_type.startswith('push_'):
        progress = easing_function(raw_progress, 'ease_out')
    else:
        progress = easing_function(raw_progress, 'ease_in_out')
    
    if anim_type == 'fade_in':
        # Fade from white to image
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(white, 1 - progress, frame, progress, 0)
    
    elif anim_type == 'slide_in_left':
        # Slide in from left
        h, w = frame.shape[:2]
        offset = int(w * (1 - progress))
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = frame[:, :w-offset]
        return result
    
    elif anim_type == 'slide_in_right':
        # Slide in from right
        h, w = frame.shape[:2]
        offset = int(w * progress)
        result = np.ones_like(frame) * 255
        if offset > 0:
            result[:, w-offset:] = frame[:, :offset]
        return result
    
    elif anim_type == 'slide_in_top':
        # Slide in from top
        h, w = frame.shape[:2]
        offset = int(h * (1 - progress))
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = frame[:h-offset, :]
        return result
    
    elif anim_type == 'slide_in_bottom':
        # Slide in from bottom
        h, w = frame.shape[:2]
        offset = int(h * progress)
        result = np.ones_like(frame) * 255
        if offset > 0:
            result[h-offset:, :] = frame[:offset, :]
        return result
    
    elif anim_type == 'zoom_in':
        # Zoom in from center
        h, w = frame.shape[:2]
        scale = 0.5 + 0.5 * progress  # Start at 50% size
        new_h, new_w = int(h * scale), int(w * scale)
        resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        
        result = np.ones_like(frame) * 255
        y_offset = (h - new_h) // 2
        x_offset = (w - new_w) // 2
        result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
        return result
    
    elif anim_type.startswith('push_'):
        # Push animation - element slides in with hand visible
        # Direction can be: push_from_left, push_from_right, push_from_top, push_from_bottom
        direction = anim_type.replace('push_from_', '')
        h, w = frame.shape[:2]
        result = np.ones_like(frame) * 255
        
        if direction == 'left':
            # Push from left side
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, offset:] = frame[:, :w-offset]
        elif direction == 'right':
            # Push from right side
            offset = int(w * progress)
            if offset > 0:
                result[:, w-offset:] = frame[:, :offset]
        elif direction == 'top':
            # Push from top
            offset = int(h * (1 - progress))
            if offset < h:
                result[offset:, :] = frame[:h-offset, :]
        elif direction == 'bottom':
            # Push from bottom
            offset = int(h * progress)
            if offset > 0:
                result[h-offset:, :] = frame[:offset, :]
        else:
            # Default to left if direction not recognized
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, offset:] = frame[:, :w-offset]
        
        return result
    
    elif anim_type == 'pop' or anim_type == 'appear':
        # Instant appearance - no animation, just show instantly
        return frame
    
    elif anim_type == 'reveal':
        # Reveal effect - progressive vertical reveal from top to bottom
        h, w = frame.shape[:2]
        reveal_height = int(h * progress)
        result = np.ones_like(frame) * 255
        if reveal_height > 0:
            result[:reveal_height, :] = frame[:reveal_height, :]
        return result
    
    elif anim_type == 'fadeblack':
        # Fade from black to image
        black = np.zeros_like(frame)
        return cv2.addWeighted(black, 1 - progress, frame, progress, 0)
    
    elif anim_type == 'fadewhite':
        # Fade from white to image (alias for fade_in)
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(white, 1 - progress, frame, progress, 0)
    
    elif anim_type == 'distance':
        # Distance/depth effect - zoom from far away
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * progress  # Start at 10% size
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            return result
        return frame
    
    elif anim_type in ['wipeleft', 'wiperight', 'wipeup', 'wipedown']:
        # Wipe transitions
        h, w = frame.shape[:2]
        result = np.ones_like(frame) * 255
        
        if anim_type == 'wipeleft':
            # Wipe from right to left
            reveal_width = int(w * progress)
            if reveal_width > 0:
                result[:, w-reveal_width:] = frame[:, w-reveal_width:]
        elif anim_type == 'wiperight':
            # Wipe from left to right
            reveal_width = int(w * progress)
            if reveal_width > 0:
                result[:, :reveal_width] = frame[:, :reveal_width]
        elif anim_type == 'wipeup':
            # Wipe from bottom to top
            reveal_height = int(h * progress)
            if reveal_height > 0:
                result[h-reveal_height:, :] = frame[h-reveal_height:, :]
        elif anim_type == 'wipedown':
            # Wipe from top to bottom (alias for reveal)
            reveal_height = int(h * progress)
            if reveal_height > 0:
                result[:reveal_height, :] = frame[:reveal_height, :]
        
        return result
    
    elif anim_type in ['slideleft', 'slideright', 'slideup', 'slidedown']:
        # Slide aliases for consistency with naming from the issue
        h, w = frame.shape[:2]
        result = np.ones_like(frame) * 255
        
        if anim_type == 'slideleft':
            # Slide from right
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, :w-offset] = frame[:, offset:]
        elif anim_type == 'slideright':
            # Slide from left
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, offset:] = frame[:, :w-offset]
        elif anim_type == 'slideup':
            # Slide from bottom
            offset = int(h * (1 - progress))
            if offset < h:
                result[:h-offset, :] = frame[offset:, :]
        elif anim_type == 'slidedown':
            # Slide from top
            offset = int(h * (1 - progress))
            if offset < h:
                result[offset:, :] = frame[:h-offset, :]
        
        return result
    
    elif anim_type in ['smoothleft', 'smoothright', 'smoothup', 'smoothdown']:
        # Smooth slide with easing (progress already has ease_in_out applied globally)
        h, w = frame.shape[:2]
        result = np.ones_like(frame) * 255
        # Use the already-eased progress for smooth motion
        
        if anim_type == 'smoothleft':
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, :w-offset] = frame[:, offset:]
        elif anim_type == 'smoothright':
            offset = int(w * (1 - progress))
            if offset < w:
                result[:, offset:] = frame[:, :w-offset]
        elif anim_type == 'smoothup':
            offset = int(h * (1 - progress))
            if offset < h:
                result[:h-offset, :] = frame[offset:, :]
        elif anim_type == 'smoothdown':
            offset = int(h * (1 - progress))
            if offset < h:
                result[offset:, :] = frame[:h-offset, :]
        
        return result
    
    elif anim_type in ['circlecrop', 'circleopen']:
        # Circle reveal effect - opens from center
        h, w = frame.shape[:2]
        center = (w // 2, h // 2)
        max_radius = int(np.sqrt(w**2 + h**2) / 2)
        radius = int(max_radius * progress)
        
        # Create circular mask
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.circle(mask, center, radius, 255, -1, cv2.LINE_AA)
        mask_3ch = cv2.merge([mask, mask, mask])
        
        # Apply mask
        result = np.ones_like(frame) * 255
        result = np.where(mask_3ch == 255, frame, result)
        return result
    
    elif anim_type == 'circleclose':
        # Circle close effect - closes to center (inverted)
        h, w = frame.shape[:2]
        center = (w // 2, h // 2)
        max_radius = int(np.sqrt(w**2 + h**2) / 2)
        radius = int(max_radius * (1 - progress))
        
        # Create circular mask
        mask = np.zeros((h, w), dtype=np.uint8)
        if radius > 0:
            cv2.circle(mask, center, radius, 255, -1, cv2.LINE_AA)
        mask_3ch = cv2.merge([mask, mask, mask])
        
        # Apply mask
        result = np.ones_like(frame) * 255
        result = np.where(mask_3ch == 255, frame, result)
        return result
    
    elif anim_type == 'rectcrop':
        # Rectangle reveal from center
        h, w = frame.shape[:2]
        reveal_w = int(w * progress)
        reveal_h = int(h * progress)
        x1 = (w - reveal_w) // 2
        y1 = (h - reveal_h) // 2
        
        result = np.ones_like(frame) * 255
        if reveal_w > 0 and reveal_h > 0:
            result[y1:y1+reveal_h, x1:x1+reveal_w] = frame[y1:y1+reveal_h, x1:x1+reveal_w]
        return result
    
    elif anim_type == 'bounce_in':
        # Bounce in with elastic bounce effect
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        scale = 0.3 + 0.7 * bounce_progress  # Start small and bounce to full size
        new_h, new_w = int(h * scale), int(w * scale)
        
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            return result
        return frame
    
    elif anim_type in ['rotate_in', 'spin_in']:
        # Rotate in from center with zoom
        h, w = frame.shape[:2]
        angle = 360 * (1 - progress)  # Rotate from 360 to 0
        scale = 0.1 + 0.9 * progress  # Zoom in while rotating
        
        # Calculate rotation matrix
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        
        # Apply rotation
        result = cv2.warpAffine(frame, rotation_matrix, (w, h), 
                                borderMode=cv2.BORDER_CONSTANT, 
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type in ['flip_in_x', 'flip_in_horizontal']:
        # Flip in around horizontal axis (3D effect)
        h, w = frame.shape[:2]
        # Simulate 3D flip by scaling height
        scale_y = progress
        new_h = max(1, int(h * scale_y))
        
        if new_h > 0:
            resized = cv2.resize(frame, (w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            result[y_offset:y_offset+new_h, :] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type in ['flip_in_y', 'flip_in_vertical']:
        # Flip in around vertical axis (3D effect)
        h, w = frame.shape[:2]
        # Simulate 3D flip by scaling width
        scale_x = progress
        new_w = max(1, int(w * scale_x))
        
        if new_w > 0:
            resized = cv2.resize(frame, (new_w, h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            x_offset = (w - new_w) // 2
            result[:, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'scale_pulse':
        # Pulse/heartbeat scale effect
        pulse_progress = easing_function(raw_progress, 'ease_in_out')
        # Create a pulse: small -> large -> normal
        if pulse_progress < 0.5:
            scale = 0.5 + 1.0 * (pulse_progress * 2)  # 0.5 to 1.5
        else:
            scale = 1.5 - 0.5 * ((pulse_progress - 0.5) * 2)  # 1.5 to 1.0
        
        h, w = frame.shape[:2]
        new_h, new_w = int(h * scale), int(w * scale)
        
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            
            if scale <= 1.0:
                # Scaling down
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                # Scaling up - crop
                y_src = (new_h - h) // 2
                x_src = (new_w - w) // 2
                result = resized[y_src:y_src+h, x_src:x_src+w]
            return result
        return frame
    
    elif anim_type in ['blur_in', 'focus_in']:
        # Blur to focus effect
        blur_amount = int(50 * (1 - progress))
        if blur_amount > 1:
            # Make blur_amount odd
            if blur_amount % 2 == 0:
                blur_amount += 1
            blurred = cv2.GaussianBlur(frame, (blur_amount, blur_amount), 0)
            # Blend between blurred and sharp
            result = cv2.addWeighted(blurred, 1 - progress, frame, progress, 0)
            return result
        return frame
    
    elif anim_type == 'elastic_in':
        # Elastic bounce effect (overshoot)
        elastic_progress = easing_function(raw_progress, 'elastic_out')
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * elastic_progress
        new_h, new_w = int(h * scale), int(w * scale)
        
        if new_h > 0 and new_w > 0 and scale <= 2.0:  # Limit max scale
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            
            # Handle both shrinking and overshooting
            if new_h <= h and new_w <= w:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                # Crop if overshooting
                y_src = max(0, (new_h - h) // 2)
                x_src = max(0, (new_w - w) // 2)
                y_end = min(y_src + h, new_h)
                x_end = min(x_src + w, new_w)
                cropped = resized[y_src:y_end, x_src:x_end]
                h_crop, w_crop = cropped.shape[:2]
                result[:h_crop, :w_crop] = cropped
            return result
        return frame
    
    elif anim_type == 'back_in':
        # Back in with overshoot
        back_progress = easing_function(raw_progress, 'back_out')
        h, w = frame.shape[:2]
        # Slide from left with overshoot
        offset = int(w * (1 - back_progress))
        result = np.ones_like(frame) * 255
        
        if back_progress <= 1.0:
            # Normal slide
            if offset < w and offset >= 0:
                result[:, offset:] = frame[:, :w-offset]
            elif offset < 0:
                # Overshoot - show part that went past
                result[:, :w+offset] = frame[:, -offset:]
        else:
            # If somehow progress > 1, just show full frame
            result = frame
        return result
    
    # Animate.css style animations - Attention Seekers
    elif anim_type == 'bounce':
        # Bounce attention seeker - bounces in place
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        # Vertical bounce displacement
        bounce_height = int(h * 0.3 * (1 - bounce_progress))
        result = np.ones_like(frame) * 255
        if bounce_height < h:
            result[bounce_height:, :] = frame[:h-bounce_height, :]
        return result
    
    elif anim_type == 'flash':
        # Flash effect - alternates opacity
        flash_count = 3
        cycle = (raw_progress * flash_count) % 1.0
        if cycle < 0.5:
            alpha = 0.3 + 0.7 * (cycle * 2)
        else:
            alpha = 1.0 - 0.7 * ((cycle - 0.5) * 2)
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
    
    elif anim_type == 'pulse':
        # Pulse effect - scales up and down
        pulse_count = 2
        cycle = (raw_progress * pulse_count) % 1.0
        scale = 1.0 + 0.05 * np.sin(cycle * np.pi * 2)
        h, w = frame.shape[:2]
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            if scale >= 1.0:
                y_offset = (new_h - h) // 2
                x_offset = (new_w - w) // 2
                result = resized[y_offset:y_offset+h, x_offset:x_offset+w]
            else:
                y_offset = (h - new_h) // 2
                x_offset = (w - new_w) // 2
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            return result
        return frame
    
    elif anim_type == 'rubberBand':
        # RubberBand effect - stretches and squashes
        cycle = raw_progress
        scale_x = 1.0 + 0.3 * np.sin(cycle * np.pi * 4)
        scale_y = 1.0 - 0.2 * np.sin(cycle * np.pi * 4)
        h, w = frame.shape[:2]
        new_h, new_w = int(h * scale_y), int(w * scale_x)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            if y_offset >= 0 and x_offset >= 0:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                y_src = max(0, -y_offset)
                x_src = max(0, -x_offset)
                y_dst = max(0, y_offset)
                x_dst = max(0, x_offset)
                h_copy = min(new_h - y_src, h - y_dst)
                w_copy = min(new_w - x_src, w - x_dst)
                result[y_dst:y_dst+h_copy, x_dst:x_dst+w_copy] = resized[y_src:y_src+h_copy, x_src:x_src+w_copy]
            return result
        return frame
    
    elif anim_type == 'shakeX':
        # Shake horizontally
        h, w = frame.shape[:2]
        shake_amount = int(w * 0.1 * np.sin(raw_progress * np.pi * 8))
        result = np.ones_like(frame) * 255
        if shake_amount >= 0:
            if shake_amount < w:
                result[:, shake_amount:] = frame[:, :w-shake_amount]
        else:
            if -shake_amount < w:
                result[:, :w+shake_amount] = frame[:, -shake_amount:]
        return result
    
    elif anim_type == 'shakeY':
        # Shake vertically
        h, w = frame.shape[:2]
        shake_amount = int(h * 0.1 * np.sin(raw_progress * np.pi * 8))
        result = np.ones_like(frame) * 255
        if shake_amount >= 0:
            if shake_amount < h:
                result[shake_amount:, :] = frame[:h-shake_amount, :]
        else:
            if -shake_amount < h:
                result[:h+shake_amount, :] = frame[-shake_amount:, :]
        return result
    
    elif anim_type == 'headShake':
        # Head shake - rotates slightly left and right
        h, w = frame.shape[:2]
        angle = 15 * np.sin(raw_progress * np.pi * 4)
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'swing':
        # Swing effect - rotates like a pendulum
        h, w = frame.shape[:2]
        angle = 15 * np.sin(raw_progress * np.pi * 2)
        center = (w // 2, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'tada':
        # Tada effect - scales and rotates
        h, w = frame.shape[:2]
        scale = 1.0 - 0.1 * np.sin(raw_progress * np.pi * 6)
        angle = 3 * np.sin(raw_progress * np.pi * 6)
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'wobble':
        # Wobble effect - moves in a wave pattern
        h, w = frame.shape[:2]
        offset_x = int(w * 0.05 * np.sin(raw_progress * np.pi * 6))
        angle = 5 * np.sin(raw_progress * np.pi * 6)
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotation_matrix[0, 2] += offset_x
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'jello':
        # Jello effect - skew/wobble like jelly
        h, w = frame.shape[:2]
        skew = 0.2 * np.sin(raw_progress * np.pi * 4)
        M = np.float32([[1, skew, 0], [0, 1, 0]])
        result = cv2.warpAffine(frame, M, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'heartBeat':
        # HeartBeat effect - double pulse
        beat_cycle = (raw_progress * 2) % 1.0
        if beat_cycle < 0.2:
            scale = 1.0 + 0.3 * (beat_cycle / 0.2)
        elif beat_cycle < 0.4:
            scale = 1.3 - 0.2 * ((beat_cycle - 0.2) / 0.2)
        elif beat_cycle < 0.6:
            scale = 1.1 + 0.2 * ((beat_cycle - 0.4) / 0.2)
        else:
            scale = 1.3 - 0.3 * ((beat_cycle - 0.6) / 0.4)
        h, w = frame.shape[:2]
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            if scale >= 1.0:
                y_offset = (new_h - h) // 2
                x_offset = (new_w - w) // 2
                result = resized[y_offset:y_offset+h, x_offset:x_offset+w]
            else:
                y_offset = (h - new_h) // 2
                x_offset = (w - new_w) // 2
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            return result
        return frame
    
    # Bounce variants
    elif anim_type == 'bounceInDown':
        # Bounce in from top
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        offset = int(h * (1 - bounce_progress))
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = frame[offset:, :]
        return result
    
    elif anim_type == 'bounceInUp':
        # Bounce in from bottom
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        offset = int(h * (1 - bounce_progress))
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = frame[:h-offset, :]
        return result
    
    elif anim_type == 'bounceInLeft':
        # Bounce in from left
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        offset = int(w * (1 - bounce_progress))
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = frame[:, offset:]
        return result
    
    elif anim_type == 'bounceInRight':
        # Bounce in from right
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        offset = int(w * (1 - bounce_progress))
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = frame[:, :w-offset]
        return result
    
    # Fade variants
    elif anim_type == 'fadeIn':
        # Simple fade in (alias for fade_in)
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(white, 1 - progress, frame, progress, 0)
    
    elif anim_type == 'fadeInDown':
        # Fade in while sliding down
        h, w = frame.shape[:2]
        offset = int(h * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = blended[:h-offset, :]
        return result
    
    elif anim_type == 'fadeInDownBig':
        # Fade in while sliding down (big distance)
        h, w = frame.shape[:2]
        offset = int(h * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = blended[:h-offset, :]
        return result
    
    elif anim_type == 'fadeInUp':
        # Fade in while sliding up
        h, w = frame.shape[:2]
        offset = int(h * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = blended[offset:, :]
        return result
    
    elif anim_type == 'fadeInUpBig':
        # Fade in while sliding up (big distance)
        h, w = frame.shape[:2]
        offset = int(h * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = blended[offset:, :]
        return result
    
    elif anim_type == 'fadeInLeft':
        # Fade in while sliding from left
        h, w = frame.shape[:2]
        offset = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = blended[:, :w-offset]
        return result
    
    elif anim_type == 'fadeInLeftBig':
        # Fade in while sliding from left (big distance)
        h, w = frame.shape[:2]
        offset = int(w * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = blended[:, :w-offset]
        return result
    
    elif anim_type == 'fadeInRight':
        # Fade in while sliding from right
        h, w = frame.shape[:2]
        offset = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = blended[:, offset:]
        return result
    
    elif anim_type == 'fadeInRightBig':
        # Fade in while sliding from right (big distance)
        h, w = frame.shape[:2]
        offset = int(w * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = blended[:, offset:]
        return result
    
    elif anim_type == 'fadeInTopLeft':
        # Fade in from top-left corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * (1 - progress))
        offset_x = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[offset_y:, offset_x:] = blended[:h-offset_y, :w-offset_x]
        return result
    
    elif anim_type == 'fadeInTopRight':
        # Fade in from top-right corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * (1 - progress))
        offset_x = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[offset_y:, :w-offset_x] = blended[:h-offset_y, offset_x:]
        return result
    
    elif anim_type == 'fadeInBottomLeft':
        # Fade in from bottom-left corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * (1 - progress))
        offset_x = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[:h-offset_y, offset_x:] = blended[offset_y:, :w-offset_x]
        return result
    
    elif anim_type == 'fadeInBottomRight':
        # Fade in from bottom-right corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * (1 - progress))
        offset_x = int(w * 0.3 * (1 - progress))
        alpha = progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(white, 1 - alpha, frame, alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[:h-offset_y, :w-offset_x] = blended[offset_y:, offset_x:]
        return result
    
    # Flip variants
    elif anim_type == 'flip':
        # Simple flip (Y-axis)
        h, w = frame.shape[:2]
        scale_x = abs(2 * progress - 1)
        new_w = max(1, int(w * scale_x))
        if new_w > 0:
            resized = cv2.resize(frame, (new_w, h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            x_offset = (w - new_w) // 2
            result[:, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'flipInX':
        # Flip in around X-axis (horizontal flip)
        h, w = frame.shape[:2]
        scale_y = progress
        new_h = max(1, int(h * scale_y))
        if new_h > 0:
            resized = cv2.resize(frame, (w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            result[y_offset:y_offset+new_h, :] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'flipInY':
        # Flip in around Y-axis (vertical flip)
        h, w = frame.shape[:2]
        scale_x = progress
        new_w = max(1, int(w * scale_x))
        if new_w > 0:
            resized = cv2.resize(frame, (new_w, h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            x_offset = (w - new_w) // 2
            result[:, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    # LightSpeed variants
    elif anim_type == 'lightSpeedInRight':
        # Light speed from right with skew
        h, w = frame.shape[:2]
        offset = int(w * (1 - progress))
        skew = -0.3 * (1 - progress)
        alpha = progress
        M = np.float32([[1, skew, offset], [0, 1, 0]])
        result = cv2.warpAffine(frame, M, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    elif anim_type == 'lightSpeedInLeft':
        # Light speed from left with skew
        h, w = frame.shape[:2]
        offset = -int(w * (1 - progress))
        skew = 0.3 * (1 - progress)
        alpha = progress
        M = np.float32([[1, skew, offset], [0, 1, 0]])
        result = cv2.warpAffine(frame, M, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    # Rotate variants
    elif anim_type == 'rotateInDownLeft':
        # Rotate in from bottom-left
        h, w = frame.shape[:2]
        angle = -45 * (1 - progress)
        alpha = progress
        center = (0, h)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, progress)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    elif anim_type == 'rotateInDownRight':
        # Rotate in from bottom-right
        h, w = frame.shape[:2]
        angle = 45 * (1 - progress)
        alpha = progress
        center = (w, h)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, progress)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    elif anim_type == 'rotateInUpLeft':
        # Rotate in from top-left
        h, w = frame.shape[:2]
        angle = 45 * (1 - progress)
        alpha = progress
        center = (0, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, progress)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    elif anim_type == 'rotateInUpRight':
        # Rotate in from top-right
        h, w = frame.shape[:2]
        angle = -45 * (1 - progress)
        alpha = progress
        center = (w, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, progress)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    # Special effects
    elif anim_type == 'hinge':
        # Hinge effect - rotates and falls from top-left
        h, w = frame.shape[:2]
        if progress < 0.8:
            angle = 80 * (progress / 0.8)
        else:
            angle = 80
        alpha = 1.0 if progress < 0.8 else 1.0 - ((progress - 0.8) / 0.2)
        center = (0, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        if progress > 0.8:
            # Add falling motion
            rotation_matrix[1, 2] += int(h * ((progress - 0.8) / 0.2) * 2)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    elif anim_type == 'jackInTheBox':
        # Jack in the box - bounces up with rotation
        bounce_progress = easing_function(raw_progress, 'bounce_out')
        h, w = frame.shape[:2]
        offset = int(h * 0.5 * (1 - bounce_progress))
        angle = 30 * (1 - progress)
        scale = 0.1 + 0.9 * bounce_progress
        center = (w // 2, h)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        rotation_matrix[1, 2] += offset
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        return result
    
    elif anim_type == 'rollIn':
        # Roll in from left
        h, w = frame.shape[:2]
        offset = int(w * (1 - progress))
        angle = -360 * (1 - progress)
        alpha = progress
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotation_matrix[0, 2] += offset
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
        return result
    
    # Zoom variants
    elif anim_type == 'zoomInDown':
        # Zoom in from top
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * progress
        offset_y = int(h * 0.5 * (1 - progress))
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2 - offset_y
            x_offset = (w - new_w) // 2
            if y_offset >= 0:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                y_src = -y_offset
                result[0:new_h+y_offset, x_offset:x_offset+new_w] = resized[y_src:, :]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomInUp':
        # Zoom in from bottom
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * progress
        offset_y = int(h * 0.5 * (1 - progress))
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2 + offset_y
            x_offset = (w - new_w) // 2
            if y_offset + new_h <= h:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                h_copy = h - y_offset
                result[y_offset:h, x_offset:x_offset+new_w] = resized[:h_copy, :]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomInLeft':
        # Zoom in from left
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * progress
        offset_x = int(w * 0.5 * (1 - progress))
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2 - offset_x
            if x_offset >= 0:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                x_src = -x_offset
                result[y_offset:y_offset+new_h, 0:new_w+x_offset] = resized[:, x_src:]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomInRight':
        # Zoom in from right
        h, w = frame.shape[:2]
        scale = 0.1 + 0.9 * progress
        offset_x = int(w * 0.5 * (1 - progress))
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2 + offset_x
            if x_offset + new_w <= w:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                w_copy = w - x_offset
                result[y_offset:y_offset+new_h, x_offset:w] = resized[:, :w_copy]
            return result
        return np.ones_like(frame) * 255
    
    # Slide variants
    elif anim_type == 'slideInUp':
        # Slide in from bottom
        h, w = frame.shape[:2]
        offset = int(h * (1 - progress))
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = frame[offset:, :]
        return result
    
    return frame


def apply_follow_svg_path_animation(frame, object_img, animation_config, frame_index, total_frames, frame_rate, width, height):
    """
    Apply a two-phase SVG animation:
    1. Progressive contour drawing (stroke only).
    2. Animated fill (reveal full color) with a pattern (diagonal, horizontal, vertical).
    """
    # 1. Configuration & Setup
    svg_path = animation_config.get('svg_path')
    if not svg_path:
        return frame

    # Resolve absolute path
    full_svg_path = svg_path
    if not os.path.isabs(svg_path) and 'base_path' in globals():
        full_svg_path = os.path.join(base_path, svg_path)
    elif not os.path.exists(svg_path):
        full_svg_path = os.path.abspath(svg_path)

    if not os.path.exists(full_svg_path):
        return frame 

    # 2. Rasterization (Cached)
    if '_full_svg_rgba' not in animation_config:
        try:
            animation_config['_full_svg_rgba'] = _rasterize_svg(full_svg_path, width, height)
        except Exception as e:
            print(f"❌ Error rasterizing SVG: {e}")
            return frame

    full_rgba = animation_config['_full_svg_rgba']
    
    # 3. Path Points (Use preextracted if available, otherwise extract and cache)
    if '_svg_points' not in animation_config:
        # Check if we have preextracted points from layer's path_config
        if '_preextracted_points' in animation_config:
            raw_points = animation_config['_preextracted_points']
            
            points = []
            if raw_points:
                # Convert to simple (x, y) tuples for the animation
                for p in raw_points:
                    if isinstance(p, dict):
                        points.append((int(p['x']), int(p['y'])))
                    elif isinstance(p, (list, tuple)) and len(p) >= 2:
                        points.append((int(p[0]), int(p[1])))
            
            # Points are already pre-processed, use them directly
            animation_config['_svg_points'] = points
        else:
            # Extract from SVG file
            try:
                # Import locally to avoid issues
                try:
                    from path_extractor import extract_path_points
                    raw_points, _ = extract_path_points(full_svg_path)
                except ImportError:
                    print("⚠️ path_extractor module not found")
                    raw_points = []
                
                points = []
                if raw_points:
                    # Normalize and scale
                    if raw_points and isinstance(raw_points[0], dict):
                        xs = [p['x'] for p in raw_points]
                        ys = [p['y'] for p in raw_points]
                    else:
                        xs = [p[0] for p in raw_points]
                        ys = [p[1] for p in raw_points]
                    if xs and ys:
                        min_x, max_x = min(xs), max(xs)
                        min_y, max_y = min(ys), max(ys)
                        orig_w = max_x - min_x
                        orig_h = max_y - min_y
                        
                        if orig_w > 0 and orig_h > 0:
                            scale_x = width / orig_w
                            scale_y = height / orig_h
                            
                            for p in raw_points:
                                if isinstance(p, dict):
                                    px = (p['x'] - min_x) * scale_x
                                    py = (p['y'] - min_y) * scale_y
                                else:
                                    px = (p[0] - min_x) * scale_x
                                    py = (p[1] - min_y) * scale_y
                                points.append((int(px), int(py)))
                
                # Use extracted points directly
                animation_config['_svg_points'] = points
            except Exception as e:
                print(f"❌ Error extracting SVG points: {e}")
                animation_config['_svg_points'] = []

    points = animation_config['_svg_points']

    # 4. Animation Timing
    contour_duration = animation_config.get('contour_duration_sec', 2.0)
    fill_duration = animation_config.get('fill_duration_sec', 1.0)
    
    # Convert to frames
    contour_frames = int(contour_duration * frame_rate)
    fill_frames = int(fill_duration * frame_rate)
    
    if contour_frames < 1: contour_frames = 1
    if fill_frames < 1: fill_frames = 1
    
    # 5. Render
    if frame_index < contour_frames:
        # Phase 1: Contour
        progress = frame_index / contour_frames
        stroke_color_raw = animation_config.get('stroke_color', (0, 0, 0))
        # Handle list/tuple wrapped in list (e.g. ["#222222"] or [[0,0,0]])
        if isinstance(stroke_color_raw, list) and len(stroke_color_raw) == 1:
            stroke_color_raw = stroke_color_raw[0]
        stroke_color = parse_color(stroke_color_raw)
        
        stroke_thickness = animation_config.get('stroke_thickness', 2)
        
        return _draw_progressive_stroke(frame, points, progress, stroke_color, stroke_thickness)
    else:
        # Phase 2: Fill
        # Draw full contour first
        stroke_color_raw = animation_config.get('stroke_color', (0, 0, 0))
        if isinstance(stroke_color_raw, list) and len(stroke_color_raw) == 1:
            stroke_color_raw = stroke_color_raw[0]
        stroke_color = parse_color(stroke_color_raw)
        
        stroke_thickness = animation_config.get('stroke_thickness', 2)
        frame_with_contour = _draw_progressive_stroke(frame, points, 1.0, stroke_color, stroke_thickness)
        
        # Fill progress
        fill_idx = frame_index - contour_frames
        fill_progress = fill_idx / fill_frames
        if fill_progress > 1.0: fill_progress = 1.0
        
        # Easing
        fill_progress = easing_function(fill_progress, animation_config.get('easing', 'ease_in_out'))
        
        # Create mask
        fill_pattern = animation_config.get('fill_pattern', 'diagonal')
        h, w = height, width
        
        mask = np.zeros((h, w), dtype=np.float32)
        
        if fill_pattern == 'horizontal':
            limit = int(w * fill_progress)
            if limit > 0:
                mask[:, :limit] = 1.0
        elif fill_pattern == 'vertical':
            limit = int(h * fill_progress)
            if limit > 0:
                mask[:limit, :] = 1.0
        elif fill_pattern == 'diagonal':
            limit = int((w + h) * fill_progress)
            # Vectorized grid creation
            y, x = np.indices((h, w))
            mask = ((x + y) < limit).astype(np.float32)
            
        # Composite
        current_rgba = full_rgba.copy()
        current_rgba[:, :, 3] = current_rgba[:, :, 3] * mask
        
        return _composite_rgba(frame_with_contour, current_rgba, width // 2, height // 2)


def apply_transform_animation(frame, layer_img, animation_config, frame_index, 
                              total_frames, frame_rate, current_pos, 
                              current_scale=1.0):
    """Apply transform animation (move/scale) to a layer.
    
    Args:
        frame: The background frame (numpy array)
        layer_img: The layer image to transform (numpy array)
        animation_config: Dict with animation parameters
        frame_index: Current frame index
        total_frames: Total frames
        frame_rate: Frame rate
        current_pos: Current position dict {'x': x, 'y': y}
        current_scale: Current scale factor
        
    Returns:
        Animated frame with transformed layer
    """
    if not animation_config or animation_config.get('type') != 'transform':
        return frame
        
    # Get target properties
    target_x = animation_config.get('target_x', current_pos.get('x', 0))
    target_y = animation_config.get('target_y', current_pos.get('y', 0))
    target_scale = animation_config.get('target_scale', current_scale)
    
    # Calculate progress
    progress = frame_index / max(1, total_frames)
    easing = animation_config.get('easing', 'ease_in_out')
    progress = easing_function(progress, easing)
    
    # Interpolate position
    start_x = current_pos.get('x', 0)
    start_y = current_pos.get('y', 0)
    
    curr_x = start_x + (target_x - start_x) * progress
    curr_y = start_y + (target_y - start_y) * progress
    
    # Interpolate scale
    curr_scale = current_scale + (target_scale - current_scale) * progress
    
    # Apply transformation
    h, w = frame.shape[:2]
    layer_h, layer_w = layer_img.shape[:2]
    
    # Resize layer if scale changed
    if curr_scale != 1.0:
        new_w = int(layer_w * curr_scale)
        new_h = int(layer_h * curr_scale)
        if new_w > 0 and new_h > 0:
            transformed_layer = cv2.resize(
                layer_img, 
                (new_w, new_h), 
                interpolation=cv2.INTER_LANCZOS4
            )
        else:
            return frame
    else:
        transformed_layer = layer_img
        
    # Composite onto frame at current position
    # Note: curr_x, curr_y are top-left coordinates
    
    # Create mask for the layer (assuming non-white pixels are content)
    gray = cv2.cvtColor(transformed_layer, cv2.COLOR_BGR2GRAY)
    mask = gray < 250
    mask_3d = np.stack([mask] * 3, axis=2).astype(np.float32)
    
    # Calculate placement bounds
    x1 = int(curr_x)
    y1 = int(curr_y)
    x2 = x1 + transformed_layer.shape[1]
    y2 = y1 + transformed_layer.shape[0]
    
    # Clip to frame bounds
    fx1 = max(0, x1)
    fy1 = max(0, y1)
    fx2 = min(w, x2)
    fy2 = min(h, y2)
    
    lx1 = fx1 - x1
    ly1 = fy1 - y1
    lx2 = lx1 + (fx2 - fx1)
    ly2 = ly1 + (fy2 - fy1)
    
    result = frame.copy()
    
    if fx2 > fx1 and fy2 > fy1:
        # Extract regions
        frame_roi = result[fy1:fy2, fx1:fx2]
        layer_roi = transformed_layer[ly1:ly2, lx1:lx2]
        mask_roi = mask_3d[ly1:ly2, lx1:lx2]
        
        # Blend
        blended = (mask_roi * layer_roi + (1 - mask_roi) * frame_roi).astype(np.uint8)
        result[fy1:fy2, fx1:fx2] = blended
        
    return result


def apply_exit_animation(frame, animation_config, frame_index, total_frames, frame_rate):
    """Apply exit animation to a frame.
    
    Args:
        frame: The frame to animate (numpy array)
        animation_config: Dict with animation parameters (type, duration, etc.)
        frame_index: Current frame index in the animation (from start of exit)
        total_frames: Total number of frames in the exit animation
        frame_rate: Frame rate of the video
        
    Returns:
        Animated frame
    """
    if not animation_config or animation_config.get('type') == 'none':
        return frame
    
    anim_type = animation_config.get('type', 'fade_out')
    # Improved default duration: 0.8s instead of 0.5s for smoother exit animations
    duration = animation_config.get('duration', 0.8)
    anim_frames = int(duration * frame_rate)
    
    if frame_index >= anim_frames:
        # Animation complete, return white frame
        return np.ones_like(frame) * 255
    
    # Use raw progress for calculations
    raw_progress = frame_index / anim_frames
    # Apply ease_in_out for smoother exit motion
    progress = easing_function(raw_progress, 'ease_in_out')
    
    if anim_type == 'fade_out':
        # Fade to white
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(frame, 1 - progress, white, progress, 0)
    
    elif anim_type == 'slide_out_left':
        # Slide out to left
        h, w = frame.shape[:2]
        offset = int(w * progress)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = frame[:, offset:]
        return result
    
    elif anim_type == 'slide_out_right':
        # Slide out to right
        h, w = frame.shape[:2]
        offset = int(w * progress)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = frame[:, :w-offset]
        return result
    
    elif anim_type == 'slide_out_top':
        # Slide out to top
        h, w = frame.shape[:2]
        offset = int(h * progress)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = frame[offset:, :]
        return result
    
    elif anim_type == 'slide_out_bottom':
        # Slide out to bottom
        h, w = frame.shape[:2]
        offset = int(h * progress)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = frame[:h-offset, :]
        return result
    
    elif anim_type == 'zoom_out':
        # Zoom out from center
        h, w = frame.shape[:2]
        scale = 1.0 + 0.5 * progress  # Grow to 150% size
        new_h, new_w = int(h * scale), int(w * scale)
        resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        
        result = np.ones_like(frame) * 255
        y_offset = (h - new_h) // 2
        x_offset = (w - new_w) // 2
        
        # Crop to fit original size
        y1 = max(0, -y_offset)
        x1 = max(0, -x_offset)
        y2 = y1 + h
        x2 = x1 + w
        
        if y2 <= new_h and x2 <= new_w:
            result = resized[y1:y2, x1:x2]
        return result
    
    elif anim_type == 'bounce_out':
        # Bounce out with elastic effect
        bounce_progress = easing_function(raw_progress, 'bounce_in')
        h, w = frame.shape[:2]
        scale = 1.0 - 0.7 * bounce_progress  # Shrink with bounce
        new_h, new_w = int(h * scale), int(w * scale)
        
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type in ['rotate_out', 'spin_out']:
        # Rotate out to center with zoom
        h, w = frame.shape[:2]
        angle = 360 * progress  # Rotate from 0 to 360
        scale = 1.0 - 0.9 * progress  # Zoom out while rotating
        
        if scale > 0:
            # Calculate rotation matrix
            center = (w // 2, h // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
            
            # Apply rotation
            result = cv2.warpAffine(frame, rotation_matrix, (w, h), 
                                    borderMode=cv2.BORDER_CONSTANT, 
                                    borderValue=(255, 255, 255))
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type in ['flip_out_x', 'flip_out_horizontal']:
        # Flip out around horizontal axis (3D effect)
        h, w = frame.shape[:2]
        scale_y = 1.0 - progress
        new_h = max(1, int(h * scale_y))
        
        if new_h > 0:
            resized = cv2.resize(frame, (w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            result[y_offset:y_offset+new_h, :] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type in ['flip_out_y', 'flip_out_vertical']:
        # Flip out around vertical axis (3D effect)
        h, w = frame.shape[:2]
        scale_x = 1.0 - progress
        new_w = max(1, int(w * scale_x))
        
        if new_w > 0:
            resized = cv2.resize(frame, (new_w, h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            x_offset = (w - new_w) // 2
            result[:, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'scale_out':
        # Simple scale down and fade out
        h, w = frame.shape[:2]
        scale = 1.0 - 0.8 * progress  # Shrink to 20% size
        new_h, new_w = int(h * scale), int(w * scale)
        
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2
            result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            
            # Also fade to white
            white = np.ones_like(frame) * 255
            result = cv2.addWeighted(result, 1 - progress * 0.5, white, progress * 0.5, 0)
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type in ['blur_out', 'focus_out']:
        # Focus to blur effect
        blur_amount = int(50 * progress)
        if blur_amount > 1:
            # Make blur_amount odd
            if blur_amount % 2 == 0:
                blur_amount += 1
            blurred = cv2.GaussianBlur(frame, (blur_amount, blur_amount), 0)
            
            # Also fade to white while blurring
            white = np.ones_like(frame) * 255
            result = cv2.addWeighted(blurred, 1 - progress * 0.5, white, progress * 0.5, 0)
            return result
        return frame
    
    elif anim_type == 'elastic_out':
        # Elastic bounce effect on exit
        elastic_progress = easing_function(raw_progress, 'elastic_in')
        h, w = frame.shape[:2]
        scale = 1.0 - elastic_progress
        
        if scale > 0 and scale <= 2.0:
            new_h, new_w = int(h * scale), int(w * scale)
            if new_h > 0 and new_w > 0:
                resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
                result = np.ones_like(frame) * 255
                y_offset = (h - new_h) // 2
                x_offset = (w - new_w) // 2
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
                return result
        return np.ones_like(frame) * 255
    
    # Bounce exit variants
    elif anim_type == 'bounceOutDown':
        # Bounce out to bottom
        bounce_progress = easing_function(raw_progress, 'bounce_in')
        h, w = frame.shape[:2]
        offset = int(h * bounce_progress)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = frame[offset:, :]
        return result
    
    elif anim_type == 'bounceOutUp':
        # Bounce out to top
        bounce_progress = easing_function(raw_progress, 'bounce_in')
        h, w = frame.shape[:2]
        offset = int(h * bounce_progress)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = frame[:h-offset, :]
        return result
    
    elif anim_type == 'bounceOutLeft':
        # Bounce out to left
        bounce_progress = easing_function(raw_progress, 'bounce_in')
        h, w = frame.shape[:2]
        offset = int(w * bounce_progress)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = frame[:, offset:]
        return result
    
    elif anim_type == 'bounceOutRight':
        # Bounce out to right
        bounce_progress = easing_function(raw_progress, 'bounce_in')
        h, w = frame.shape[:2]
        offset = int(w * bounce_progress)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = frame[:, :w-offset]
        return result
    
    # Fade exit variants
    elif anim_type == 'fadeOut':
        # Simple fade out (to white)
        white = np.ones_like(frame) * 255
        return cv2.addWeighted(frame, 1 - progress, white, progress, 0)
    
    elif anim_type == 'fadeOutDown':
        # Fade out while sliding down
        h, w = frame.shape[:2]
        offset = int(h * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = blended[offset:, :]
        return result
    
    elif anim_type == 'fadeOutDownBig':
        # Fade out while sliding down (big distance)
        h, w = frame.shape[:2]
        offset = int(h * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[:h-offset, :] = blended[offset:, :]
        return result
    
    elif anim_type == 'fadeOutUp':
        # Fade out while sliding up
        h, w = frame.shape[:2]
        offset = int(h * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = blended[:h-offset, :]
        return result
    
    elif anim_type == 'fadeOutUpBig':
        # Fade out while sliding up (big distance)
        h, w = frame.shape[:2]
        offset = int(h * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < h:
            result[offset:, :] = blended[:h-offset, :]
        return result
    
    elif anim_type == 'fadeOutLeft':
        # Fade out while sliding to left
        h, w = frame.shape[:2]
        offset = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = blended[:, offset:]
        return result
    
    elif anim_type == 'fadeOutLeftBig':
        # Fade out while sliding to left (big distance)
        h, w = frame.shape[:2]
        offset = int(w * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, :w-offset] = blended[:, offset:]
        return result
    
    elif anim_type == 'fadeOutRight':
        # Fade out while sliding to right
        h, w = frame.shape[:2]
        offset = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = blended[:, :w-offset]
        return result
    
    elif anim_type == 'fadeOutRightBig':
        # Fade out while sliding to right (big distance)
        h, w = frame.shape[:2]
        offset = int(w * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset < w:
            result[:, offset:] = blended[:, :w-offset]
        return result
    
    elif anim_type == 'fadeOutTopLeft':
        # Fade out to top-left corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * progress)
        offset_x = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[offset_y:, offset_x:] = blended[:h-offset_y, :w-offset_x]
        return result
    
    elif anim_type == 'fadeOutTopRight':
        # Fade out to top-right corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * progress)
        offset_x = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[offset_y:, :w-offset_x] = blended[:h-offset_y, offset_x:]
        return result
    
    elif anim_type == 'fadeOutBottomLeft':
        # Fade out to bottom-left corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * progress)
        offset_x = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[:h-offset_y, offset_x:] = blended[offset_y:, :w-offset_x]
        return result
    
    elif anim_type == 'fadeOutBottomRight':
        # Fade out to bottom-right corner
        h, w = frame.shape[:2]
        offset_y = int(h * 0.3 * progress)
        offset_x = int(w * 0.3 * progress)
        alpha = 1 - progress
        white = np.ones_like(frame) * 255
        blended = cv2.addWeighted(frame, alpha, white, 1 - alpha, 0)
        result = np.ones_like(frame) * 255
        if offset_y < h and offset_x < w:
            result[:h-offset_y, :w-offset_x] = blended[offset_y:, offset_x:]
        return result
    
    # Flip exit variants
    elif anim_type == 'flipOutX':
        # Flip out around X-axis (horizontal flip)
        h, w = frame.shape[:2]
        scale_y = 1.0 - progress
        new_h = max(1, int(h * scale_y))
        if new_h > 0:
            resized = cv2.resize(frame, (w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            result[y_offset:y_offset+new_h, :] = resized
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'flipOutY':
        # Flip out around Y-axis (vertical flip)
        h, w = frame.shape[:2]
        scale_x = 1.0 - progress
        new_w = max(1, int(w * scale_x))
        if new_w > 0:
            resized = cv2.resize(frame, (new_w, h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            x_offset = (w - new_w) // 2
            result[:, x_offset:x_offset+new_w] = resized
            return result
        return np.ones_like(frame) * 255
    
    # LightSpeed exit variants
    elif anim_type == 'lightSpeedOutRight':
        # Light speed exit to right with skew
        h, w = frame.shape[:2]
        offset = int(w * progress)
        skew = 0.3 * progress
        alpha = 1 - progress
        M = np.float32([[1, skew, offset], [0, 1, 0]])
        result = cv2.warpAffine(frame, M, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    elif anim_type == 'lightSpeedOutLeft':
        # Light speed exit to left with skew
        h, w = frame.shape[:2]
        offset = -int(w * progress)
        skew = -0.3 * progress
        alpha = 1 - progress
        M = np.float32([[1, skew, offset], [0, 1, 0]])
        result = cv2.warpAffine(frame, M, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    # Rotate exit variants
    elif anim_type == 'rotateOutDownLeft':
        # Rotate out to bottom-left
        h, w = frame.shape[:2]
        angle = -45 * progress
        alpha = 1 - progress
        scale = 1.0 - progress * 0.5
        center = (0, h)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    elif anim_type == 'rotateOutDownRight':
        # Rotate out to bottom-right
        h, w = frame.shape[:2]
        angle = 45 * progress
        alpha = 1 - progress
        scale = 1.0 - progress * 0.5
        center = (w, h)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    elif anim_type == 'rotateOutUpLeft':
        # Rotate out to top-left
        h, w = frame.shape[:2]
        angle = 45 * progress
        alpha = 1 - progress
        scale = 1.0 - progress * 0.5
        center = (0, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    elif anim_type == 'rotateOutUpRight':
        # Rotate out to top-right
        h, w = frame.shape[:2]
        angle = -45 * progress
        alpha = 1 - progress
        scale = 1.0 - progress * 0.5
        center = (w, 0)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    # Roll exit
    elif anim_type == 'rollOut':
        # Roll out to right
        h, w = frame.shape[:2]
        offset = int(w * progress)
        angle = 360 * progress
        alpha = 1 - progress
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotation_matrix[0, 2] += offset
        result = cv2.warpAffine(frame, rotation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=(255, 255, 255))
        white = np.ones_like(frame) * 255
        result = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
        return result
    
    # Zoom exit variants
    elif anim_type == 'zoomOutDown':
        # Zoom out to bottom
        h, w = frame.shape[:2]
        scale = 1.0 - 0.9 * progress
        offset_y = int(h * 0.5 * progress)
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2 + offset_y
            x_offset = (w - new_w) // 2
            if y_offset + new_h <= h:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                h_copy = h - y_offset
                result[y_offset:h, x_offset:x_offset+new_w] = resized[:h_copy, :]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomOutUp':
        # Zoom out to top
        h, w = frame.shape[:2]
        scale = 1.0 - 0.9 * progress
        offset_y = int(h * 0.5 * progress)
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2 - offset_y
            x_offset = (w - new_w) // 2
            if y_offset >= 0:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                y_src = -y_offset
                result[0:new_h+y_offset, x_offset:x_offset+new_w] = resized[y_src:, :]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomOutLeft':
        # Zoom out to left
        h, w = frame.shape[:2]
        scale = 1.0 - 0.9 * progress
        offset_x = int(w * 0.5 * progress)
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2 - offset_x
            if x_offset >= 0:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                x_src = -x_offset
                result[y_offset:y_offset+new_h, 0:new_w+x_offset] = resized[:, x_src:]
            return result
        return np.ones_like(frame) * 255
    
    elif anim_type == 'zoomOutRight':
        # Zoom out to right
        h, w = frame.shape[:2]
        scale = 1.0 - 0.9 * progress
        offset_x = int(w * 0.5 * progress)
        new_h, new_w = int(h * scale), int(w * scale)
        if new_h > 0 and new_w > 0:
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            result = np.ones_like(frame) * 255
            y_offset = (h - new_h) // 2
            x_offset = (w - new_w) // 2 + offset_x
            if x_offset + new_w <= w:
                result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
            else:
                w_copy = w - x_offset
                result[y_offset:y_offset+new_h, x_offset:w] = resized[:, :w_copy]
            return result
        return np.ones_like(frame) * 255
    
    return frame


def apply_pointing_animation(
    frame,
    animation_config,
    frame_index,
    total_frames,
    frame_rate,
    hand,
    hand_mask_inv,
    hand_ht,
    hand_wd,
    content_bbox
):
    """Apply pointing animation with hand overlay to a frame.
    
    This function creates a pointing animation where a hand appears,
    points to a specific layer with configurable direction, holds the
    pointing gesture, and then exits downward.
    
    Args:
        frame: The frame to overlay the pointing hand on (numpy array)
        animation_config: Dict with animation parameters (type, direction, duration, etc.)
        frame_index: Current frame index in the animation
        total_frames: Total number of frames in the animation
        frame_rate: Frame rate of the video
        hand: Hand image (numpy array)
        hand_mask_inv: Inverted hand mask (numpy array)
        hand_ht: Hand height
        hand_wd: Hand width
        content_bbox: Bounding box of content to point at (x1, y1, x2, y2) or None
        
    Returns:
        Frame with pointing hand overlay
    """
    if hand is None or content_bbox is None:
        return frame
    
    direction = animation_config.get('direction', 'left')
    hand_scale = animation_config.get('hand_scale', 1.0)
    
    # Apply hand scaling if specified
    if hand_scale != 1.0:
        new_hand_wd = int(hand_wd * hand_scale)
        new_hand_ht = int(hand_ht * hand_scale)
        if new_hand_wd > 0 and new_hand_ht > 0:
            hand = cv2.resize(hand, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_mask_inv = cv2.resize(hand_mask_inv, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
            hand_wd = new_hand_wd
            hand_ht = new_hand_ht
    
    # Get frame dimensions
    frame_h, frame_w = frame.shape[:2]
    
    # Parse content bounding box
    content_x1, content_y1, content_x2, content_y2 = content_bbox
    content_center_x = (content_x1 + content_x2) // 2
    content_center_y = (content_y1 + content_y2) // 2
    
    # Animation phases: Enter (30%), Hold (50%), Exit (20%)
    enter_duration = 0.3
    hold_duration = 0.5
    exit_duration = 0.2
    
    enter_frames = int(total_frames * enter_duration)
    hold_frames = int(total_frames * hold_duration)
    exit_frames = total_frames - enter_frames - hold_frames
    
    # Determine animation phase
    if frame_index < enter_frames:
        # Enter phase
        phase = 'enter'
        phase_progress = frame_index / max(1, enter_frames)
        progress = easing_function(phase_progress, 'ease_out')
    elif frame_index < enter_frames + hold_frames:
        # Hold phase
        phase = 'hold'
        progress = 1.0
    else:
        # Exit phase
        phase = 'exit'
        phase_progress = (frame_index - enter_frames - hold_frames) / max(1, exit_frames)
        progress = easing_function(phase_progress, 'ease_in')
    
    # Transform hand based on direction
    # Assume base hand points to the right
    if direction == 'left':
        # Point left: flip horizontally
        hand_transformed = cv2.flip(hand, 1)
        hand_mask_inv_transformed = cv2.flip(hand_mask_inv, 1)
        # Position hand on the right side of content
        # Tip of finger (left side of image) should be at content_x2
        # Overlap slightly to point AT the content
        overlap = 20
        target_x = content_x2 - overlap
        
        if phase == 'enter':
            # Enter from right edge
            hand_x = int(frame_w + (target_x - frame_w) * progress)
        elif phase == 'hold':
            hand_x = target_x
        else:  # exit
            # Exit downward
            hand_x = target_x
        
        if phase == 'exit':
            hand_y = int((content_center_y - hand_ht // 2) + (hand_ht * 1.2 * progress))
        else:
            hand_y = content_center_y - hand_ht // 2
            
    elif direction == 'right':
        # Point right: no flip needed
        hand_transformed = hand.copy()
        hand_mask_inv_transformed = hand_mask_inv.copy()
        # Position hand on the left side of content
        # Tip of finger (right side of image) should be at content_x1
        overlap = 20
        target_x = content_x1 - hand_wd + overlap
        
        if phase == 'enter':
            # Enter from left edge
            hand_x = int(-hand_wd + (target_x - (-hand_wd)) * progress)
        elif phase == 'hold':
            hand_x = target_x
        else:  # exit
            hand_x = target_x
        
        if phase == 'exit':
            hand_y = int((content_center_y - hand_ht // 2) + (hand_ht * 1.2 * progress))
        else:
            hand_y = content_center_y - hand_ht // 2
            
    elif direction == 'up':
        # Point up: rotate 90 degrees counter-clockwise
        hand_transformed = cv2.rotate(hand, cv2.ROTATE_90_COUNTERCLOCKWISE)
        hand_mask_inv_transformed = cv2.rotate(hand_mask_inv, cv2.ROTATE_90_COUNTERCLOCKWISE)
        hand_wd, hand_ht = hand_ht, hand_wd  # Swap dimensions after rotation
        # Position hand at the bottom of content
        # Tip of finger (top side of image) should be at content_y2
        overlap = 20
        target_y = content_y2 - overlap
        
        hand_x = content_center_x - hand_wd // 2
        
        if phase == 'enter':
            # Enter from bottom edge
            hand_y = int(frame_h + (target_y - frame_h) * progress)
        elif phase == 'hold':
            hand_y = target_y
        else:  # exit
            # Exit downward (but already at bottom, so just fade/move down more)
            hand_y = target_y + int(hand_ht * 0.5 * progress)
            
    elif direction == 'down':
        # Point down: rotate 90 degrees clockwise
        hand_transformed = cv2.rotate(hand, cv2.ROTATE_90_CLOCKWISE)
        hand_mask_inv_transformed = cv2.rotate(hand_mask_inv, cv2.ROTATE_90_CLOCKWISE)
        hand_wd, hand_ht = hand_ht, hand_wd  # Swap dimensions after rotation
        # Position hand at the top of content
        # Tip of finger (bottom side of image) should be at content_y1
        overlap = 20
        target_y = content_y1 - hand_ht + overlap
        
        hand_x = content_center_x - hand_wd // 2
        
        if phase == 'enter':
            # Enter from top edge
            hand_y = int(-hand_ht + (target_y - (-hand_ht)) * progress)
        elif phase == 'hold':
            hand_y = target_y
        else:  # exit
            # Exit downward
            hand_y = int(target_y + (hand_ht * 1.5 * progress))
    else:
        # Default to left if direction not recognized
        hand_transformed = cv2.flip(hand, 1)
        hand_mask_inv_transformed = cv2.flip(hand_mask_inv, 1)
        hand_x = content_x2 - 20
        hand_y = content_center_y - hand_ht // 2
    
    # Create result frame
    result = frame.copy()
    
    # Draw hand on frame
    if hand_transformed is not None and hand_mask_inv_transformed is not None:
        result = draw_hand_on_img(
            result, hand_transformed, hand_x, hand_y,
            hand_mask_inv_transformed, hand_ht, hand_wd,
            frame_h, frame_w
        )
    
    return result


def generate_morph_frames(frame1, frame2, num_frames):
    """Generate morph transition frames between two frames.
    
    This function creates a smooth morphing transition that handles both
    opacity blending and position changes when content is at different locations.
    
    Args:
        frame1: Starting frame
        frame2: Ending frame
        num_frames: Number of transition frames to generate
        
    Returns:
        List of morphed frames
    """
    if num_frames <= 0:
        return []
    
    morph_frames = []
    
    # Detect content regions in both frames (non-white pixels)
    # A pixel is considered content if it's significantly different from white (255,255,255)
    threshold = 250
    frame1_mask = np.any(frame1 < threshold, axis=2).astype(np.uint8) * 255
    frame2_mask = np.any(frame2 < threshold, axis=2).astype(np.uint8) * 255
    
    # Find bounding boxes of content in both frames
    def get_content_bbox(mask):
        """Get bounding box of non-zero pixels in mask"""
        coords = np.argwhere(mask > 0)
        if len(coords) == 0:
            return None
        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)
        return (x_min, y_min, x_max, y_max)
    
    bbox1 = get_content_bbox(frame1_mask)
    bbox2 = get_content_bbox(frame2_mask)
    
    # If no content in either frame, just do simple blending
    if bbox1 is None or bbox2 is None:
        for i in range(num_frames):
            alpha = (i + 1) / (num_frames + 1)
            morphed = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            morph_frames.append(morphed)
        return morph_frames
    
    # Calculate centers of content regions
    center1_x = (bbox1[0] + bbox1[2]) / 2
    center1_y = (bbox1[1] + bbox1[3]) / 2
    center2_x = (bbox2[0] + bbox2[2]) / 2
    center2_y = (bbox2[1] + bbox2[3]) / 2
    
    # Check if there's significant position difference
    position_diff = np.sqrt((center2_x - center1_x)**2 + (center2_y - center1_y)**2)
    
    # If positions are very similar (less than 10 pixels apart), use simple blending
    if position_diff < 10:
        for i in range(num_frames):
            alpha = (i + 1) / (num_frames + 1)
            morphed = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            morph_frames.append(morphed)
    else:
        # Position-aware morphing: blend while interpolating positions
        for i in range(num_frames):
            alpha = (i + 1) / (num_frames + 1)
            
            # Interpolate center position
            interp_center_x = center1_x * (1 - alpha) + center2_x * alpha
            interp_center_y = center1_y * (1 - alpha) + center2_y * alpha
            
            # Calculate translation needed for each frame
            offset1_x = interp_center_x - center1_x
            offset1_y = interp_center_y - center1_y
            offset2_x = interp_center_x - center2_x
            offset2_y = interp_center_y - center2_y
            
            # Create translation matrices
            h, w = frame1.shape[:2]
            
            # Translate frame1 content toward target position
            M1 = np.float32([[1, 0, offset1_x], [0, 1, offset1_y]])
            frame1_translated = cv2.warpAffine(frame1, M1, (w, h), 
                                              borderMode=cv2.BORDER_CONSTANT,
                                              borderValue=(255, 255, 255))
            
            # Translate frame2 content toward intermediate position
            M2 = np.float32([[1, 0, offset2_x], [0, 1, offset2_y]])
            frame2_translated = cv2.warpAffine(frame2, M2, (w, h),
                                              borderMode=cv2.BORDER_CONSTANT,
                                              borderValue=(255, 255, 255))
            
            # Blend the translated frames
            morphed = cv2.addWeighted(frame1_translated, 1 - alpha, frame2_translated, alpha, 0)
            morph_frames.append(morphed)
    
    return morph_frames


def evaluate_bezier_cubic(p0, p1, p2, p3, t):
    """Evaluate a cubic Bezier curve at parameter t.
    
    Args:
        p0, p1, p2, p3: Control points as (x, y) tuples
        t: Parameter from 0 to 1
        
    Returns:
        (x, y) point on the curve
    """
    t2 = t * t
    t3 = t2 * t
    mt = 1 - t
    mt2 = mt * mt
    mt3 = mt2 * mt
    
    x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
    y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]
    
    return (x, y)


def evaluate_bezier_quadratic(p0, p1, p2, t):
    """Evaluate a quadratic Bezier curve at parameter t.
    
    Args:
        p0, p1, p2: Control points as (x, y) tuples
        t: Parameter from 0 to 1
        
    Returns:
        (x, y) point on the curve
    """
    mt = 1 - t
    mt2 = mt * mt
    t2 = t * t
    
    x = mt2 * p0[0] + 2 * mt * t * p1[0] + t2 * p2[0]
    y = mt2 * p0[1] + 2 * mt * t * p1[1] + t2 * p2[1]
    
    return (x, y)


def evaluate_path_at_time(path_config, t):
    """Evaluate a path at normalized time t (0 to 1).
    
    Args:
        path_config: Dictionary containing path configuration:
            - type: "bezier_cubic", "bezier_quadratic", "linear", or "spline"
            - points: List of control points [(x1, y1), (x2, y2), ...]
            - For bezier_cubic: needs 4 points (or multiples of 3 after first)
            - For bezier_quadratic: needs 3 points (or multiples of 2 after first)
            - For linear: needs 2+ points
            - For spline: needs 4+ points (uses cubic interpolation)
        t: Time parameter from 0 to 1
        
    Returns:
        (x, y, angle) tuple - position and tangent angle in degrees
    """
    path_type = path_config.get('type', 'linear')
    points = path_config.get('points', [])
    
    if len(points) < 2:
        return (0, 0, 0)
    
    if path_type == 'linear':
        # Simple linear interpolation between points
        if len(points) == 2:
            p0, p1 = points[0], points[1]
            x = p0[0] + t * (p1[0] - p0[0])
            y = p0[1] + t * (p1[1] - p0[1])
            angle = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            return (x, y, angle)
        else:
            # Multiple segments - find which segment t falls into
            num_segments = len(points) - 1
            segment_length = 1.0 / num_segments
            segment_idx = min(int(t / segment_length), num_segments - 1)
            local_t = (t - segment_idx * segment_length) / segment_length
            
            p0 = points[segment_idx]
            p1 = points[segment_idx + 1]
            x = p0[0] + local_t * (p1[0] - p0[0])
            y = p0[1] + local_t * (p1[1] - p0[1])
            angle = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            return (x, y, angle)
    
    elif path_type == 'bezier_cubic':
        # Cubic Bezier curve
        if len(points) >= 4:
            # Use first 4 points for single curve
            # For multiple curves, we'd need to segment t appropriately
            p0, p1, p2, p3 = points[:4]
            pos = evaluate_bezier_cubic(p0, p1, p2, p3, t)
            
            # Calculate tangent for angle (derivative of bezier)
            # Tangent at t: 3(1-t)²(p1-p0) + 6(1-t)t(p2-p1) + 3t²(p3-p2)
            mt = 1 - t
            dx = 3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
            dy = 3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
            angle = math.degrees(math.atan2(dy, dx))
            
            return (pos[0], pos[1], angle)
    
    elif path_type == 'bezier_quadratic':
        # Quadratic Bezier curve
        if len(points) >= 3:
            p0, p1, p2 = points[:3]
            pos = evaluate_bezier_quadratic(p0, p1, p2, t)
            
            # Calculate tangent for angle
            # Tangent at t: 2(1-t)(p1-p0) + 2t(p2-p1)
            mt = 1 - t
            dx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            dy = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            angle = math.degrees(math.atan2(dy, dx))
            
            return (pos[0], pos[1], angle)
    
    elif path_type == 'spline':
        # Catmull-Rom spline interpolation
        if len(points) >= 4:
            # Find which segment we're on
            num_segments = len(points) - 3
            segment_length = 1.0 / num_segments
            segment_idx = min(int(t / segment_length), num_segments - 1)
            local_t = (t - segment_idx * segment_length) / segment_length
            
            # Get 4 control points for this segment
            p0 = points[segment_idx]
            p1 = points[segment_idx + 1]
            p2 = points[segment_idx + 2]
            p3 = points[segment_idx + 3]
            
            # Catmull-Rom spline formula
            t2 = local_t * local_t
            t3 = t2 * local_t
            
            x = 0.5 * ((2 * p1[0]) +
                      (-p0[0] + p2[0]) * local_t +
                      (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 +
                      (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3)
            
            y = 0.5 * ((2 * p1[1]) +
                      (-p0[1] + p2[1]) * local_t +
                      (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 +
                      (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3)
            
            # Calculate tangent
            dx = 0.5 * ((-p0[0] + p2[0]) +
                       2 * (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * local_t +
                       3 * (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t2)
            
            dy = 0.5 * ((-p0[1] + p2[1]) +
                       2 * (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * local_t +
                       3 * (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t2)
            
            angle = math.degrees(math.atan2(dy, dx))
            return (x, y, angle)
    
    # Fallback: return first point
    return (points[0][0], points[0][1], 0)


def apply_speed_curve(t, speed_profile='linear'):
    """Apply a speed curve to the time parameter.
    
    Args:
        t: Time parameter from 0 to 1
        speed_profile: Type of speed curve
            - 'linear': constant speed
            - 'ease_in': slow start
            - 'ease_out': slow end
            - 'ease_in_out': slow start and end
            
    Returns:
        Modified time parameter
    """
    if speed_profile == 'ease_in':
        return t * t
    elif speed_profile == 'ease_out':
        return 1 - (1 - t) * (1 - t)
    elif speed_profile == 'ease_in_out':
        if t < 0.5:
            return 2 * t * t
        else:
            return 1 - 2 * (1 - t) * (1 - t)
    else:  # linear
        return t


def draw_path_progressive(frame, path_config, progress, color=(0, 0, 0), thickness=2):
    """Draw a path progressively from start to current progress.
    
    Args:
        frame: Frame to draw on
        path_config: Path configuration dictionary
        progress: How much of the path to draw (0 to 1)
        color: Line color (BGR tuple)
        thickness: Line thickness
        
    Returns:
        Frame with path drawn
    """
    result = frame.copy()
    
    if progress <= 0:
        return result
    
    # Sample points along the path
    num_samples = 100
    points = []
    for i in range(int(num_samples * progress) + 1):
        t = i / num_samples
        if t > progress:
            t = progress
        x, y, _ = evaluate_path_at_time(path_config, t)
        points.append((int(x), int(y)))
    
    # Draw lines between consecutive points
    for i in range(len(points) - 1):
        cv2.line(result, points[i], points[i + 1], color, thickness, cv2.LINE_AA)
    
    return result


def apply_path_animation(layer_img, path_config, frame_index, total_frames, orient_to_path=False):
    """Apply path animation to move and optionally rotate an object along a path.
    
    Args:
        layer_img: The layer image to animate
        path_config: Path configuration dictionary with:
            - type: path type (bezier_cubic, bezier_quadratic, linear, spline)
            - points: list of control points
            - speed_profile: optional speed curve ('linear', 'ease_in', 'ease_out', 'ease_in_out')
        frame_index: Current frame index
        total_frames: Total frames in animation
        orient_to_path: Whether to rotate object to face path direction
        
    Returns:
        Positioned and optionally rotated frame
    """
    h, w = layer_img.shape[:2]
    
    # Calculate progress
    t = frame_index / max(total_frames - 1, 1)
    
    # Apply speed curve if specified
    speed_profile = path_config.get('speed_profile', 'linear')
    t = apply_speed_curve(t, speed_profile)
    
    # Get position and angle on path
    x, y, angle = evaluate_path_at_time(path_config, t)
    
    # Create white canvas
    result = np.ones((h, w, 3), dtype=np.uint8) * 255
    
    # Get layer dimensions
    layer_h, layer_w = layer_img.shape[:2]
    
    # Calculate center offset
    center_x = int(x)
    center_y = int(y)
    
    # Apply rotation if orient_to_path is enabled
    if orient_to_path:
        # Get rotation matrix
        rotation_center = (layer_w // 2, layer_h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(rotation_center, -angle, 1.0)
        
        # Rotate the layer
        rotated_layer = cv2.warpAffine(layer_img, rotation_matrix, (layer_w, layer_h),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
    else:
        rotated_layer = layer_img
    
    # Calculate position to place the layer (centered at path point)
    start_x = center_x - layer_w // 2
    start_y = center_y - layer_h // 2
    
    # Clip to bounds and place layer
    if 0 <= start_x < w and 0 <= start_y < h:
        end_x = min(start_x + layer_w, w)
        end_y = min(start_y + layer_h, h)
        
        if start_x >= 0 and start_y >= 0:
            src_start_x = max(0, -start_x)
            src_start_y = max(0, -start_y)
            src_end_x = src_start_x + (end_x - max(0, start_x))
            src_end_y = src_start_y + (end_y - max(0, start_y))
            
            dst_start_x = max(0, start_x)
            dst_start_y = max(0, start_y)
            
            # Only copy non-white pixels
            layer_region = rotated_layer[src_start_y:src_end_y, src_start_x:src_end_x]
            mask = np.any(layer_region < 250, axis=2)
            
            result[dst_start_y:end_y, dst_start_x:end_x][mask] = layer_region[mask]
    
    return result


def draw_character_by_character_text(
    variables, skip_rate=5, mode='draw',
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    text_config=None
):
    """
    Draw text character-by-character with precise timing control.
    Each character appears completely before moving to the next.
    
    Args:
        variables: AllVariables object with image data
        skip_rate: Frame skip rate for animation speed (frames per character)
        mode: 'draw' for normal drawing, 'eraser' for eraser mode, 'static' for no animation
        eraser: Eraser image (for eraser mode)
        eraser_mask_inv: Inverted eraser mask (for eraser mode)
        eraser_ht, eraser_wd: Eraser dimensions
        text_config: Text configuration with timing parameters
    """
    if mode == 'eraser':
        variables.drawn_frame[:, :, :] = variables.img
    
    # Get configuration parameters
    pause_after_char = 0
    pause_after_word = 0
    char_duration_frames = skip_rate  # Default frames per character
    
    if text_config:
        pause_after_char = text_config.get('pause_after_char', 0)
        pause_after_word = text_config.get('pause_after_word', 0)
        char_duration_frames = text_config.get('char_duration_frames', skip_rate)
    
    # Convert to grayscale and threshold to find text pixels
    img_thresh = variables.img_thresh.copy()
    height, width = img_thresh.shape
    
    # Use the original render_text_to_image to get character positions
    # We need to render each character separately and track positions
    text = text_config.get('text', '') if text_config else ''
    if not text:
        return
    
    # Process text character by character
    chars_to_draw = []
    for char in text:
        if char == '\n':
            chars_to_draw.append({'char': char, 'is_newline': True})
        elif char.isspace():
            chars_to_draw.append({'char': char, 'is_space': True})
        else:
            chars_to_draw.append({'char': char, 'is_char': True})
    
    # Find columns with text content for each character region
    # We'll divide the width by approximate character count
    columns_with_text = []
    for x in range(width):
        column = img_thresh[:, x]
        if np.any(column < 250):  # Has dark pixels (text)
            columns_with_text.append(x)
    
    if len(columns_with_text) == 0:
        return
    
    # Group columns by character based on spacing
    # Find gaps in columns to identify character boundaries
    char_column_groups = []
    if columns_with_text:
        current_group = [columns_with_text[0]]
        for i in range(1, len(columns_with_text)):
            if columns_with_text[i] - columns_with_text[i-1] > 3:  # Gap detected
                char_column_groups.append(current_group)
                current_group = [columns_with_text[i]]
            else:
                current_group.append(columns_with_text[i])
        char_column_groups.append(current_group)
    
    # Draw each character group
    counter = 0
    char_idx = 0
    is_word_start = True
    
    for group_idx, column_group in enumerate(char_column_groups):
        # Draw all columns in this character group
        for x in column_group:
            column = img_thresh[:, x]
            text_pixels = np.where(column < 250)[0]
            
            if len(text_pixels) > 0:
                # Group consecutive pixels into segments
                segments = []
                start_y = text_pixels[0]
                prev_y = text_pixels[0]
                
                for y in text_pixels[1:]:
                    if y - prev_y > 3:  # Gap detected
                        segments.append((start_y, prev_y))
                        start_y = y
                    prev_y = y
                segments.append((start_y, prev_y))
                
                # Draw all segments in this column
                for y_start, y_end in segments:
                    if mode == 'eraser':
                        variables.drawn_frame[y_start:y_end+1, x] = 255
                    else:
                        variables.drawn_frame[y_start:y_end+1, x] = variables.img[y_start:y_end+1, x]
        
        # After character is drawn, position hand and write frames
        if column_group:
            hand_coord_x = column_group[len(column_group)//2]
            # Find middle Y for this character
            column = img_thresh[:, hand_coord_x]
            text_pixels = np.where(column < 250)[0]
            hand_coord_y = text_pixels[len(text_pixels)//2] if len(text_pixels) > 0 else height // 2
            
            # Draw hand or eraser
            if mode == 'static':
                drawn_frame_with_hand = variables.drawn_frame.copy()
            elif mode == 'eraser' and eraser is not None:
                drawn_frame_with_hand = draw_eraser_on_img(
                    variables.drawn_frame.copy(), eraser.copy(),
                    hand_coord_x, hand_coord_y,
                    eraser_mask_inv, eraser_ht, eraser_wd,
                    variables.resize_ht, variables.resize_wd
                )
            else:
                drawn_frame_with_hand = draw_hand_on_img(
                    variables.drawn_frame.copy(), variables.hand,
                    hand_coord_x, hand_coord_y,
                    variables.hand_mask_inv,
                    variables.hand_ht, variables.hand_wd,
                    variables.resize_ht, variables.resize_wd
                )
            
            # Write frames for this character
            for _ in range(char_duration_frames):
                if variables.watermark_path:
                    drawn_frame_with_hand = apply_watermark(
                        drawn_frame_with_hand, variables.watermark_path,
                        variables.watermark_position, variables.watermark_opacity,
                        variables.watermark_scale
                    )
                variables.video_object.write(drawn_frame_with_hand)
                variables.frames_written += 1
            
            # Pause after character if configured
            if pause_after_char > 0:
                for _ in range(pause_after_char):
                    variables.video_object.write(drawn_frame_with_hand)
                    variables.frames_written += 1
            
            # Check if word ended (next character is space or we're at end)
            char_idx += 1
            if char_idx < len(chars_to_draw):
                if chars_to_draw[char_idx].get('is_space') or chars_to_draw[char_idx].get('is_newline'):
                    # Word ended, apply pause
                    if pause_after_word > 0:
                        for _ in range(pause_after_word):
                            variables.video_object.write(drawn_frame_with_hand)
                            variables.frames_written += 1


def draw_word_by_word_text(
    variables, skip_rate=5, mode='draw',
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    text_config=None
):
    """
    Draw text word-by-word with typing animation.
    Each word appears completely before moving to the next.
    
    Args:
        variables: AllVariables object with image data
        skip_rate: Frame skip rate for animation speed (frames per word)
        mode: 'draw' for normal drawing, 'eraser' for eraser mode
        text_config: Text configuration with timing parameters
    """
    if mode == 'eraser':
        variables.drawn_frame[:, :, :] = variables.img
    
    # Get configuration parameters
    pause_after_word = text_config.get('pause_after_word', 0) if text_config else 0
    word_duration_frames = text_config.get('word_duration_frames', skip_rate) if text_config else skip_rate
    
    # Convert to grayscale and threshold
    img_thresh = variables.img_thresh.copy()
    height, width = img_thresh.shape
    
    # Find all columns with text
    columns_with_text = []
    for x in range(width):
        column = img_thresh[:, x]
        if np.any(column < 250):
            columns_with_text.append(x)
    
    if not columns_with_text:
        return
    
    # Group columns by words (larger gaps between words)
    word_column_groups = []
    if columns_with_text:
        current_group = [columns_with_text[0]]
        for i in range(1, len(columns_with_text)):
            # Larger gap threshold for word boundaries (e.g., 15 pixels)
            if columns_with_text[i] - columns_with_text[i-1] > 15:
                word_column_groups.append(current_group)
                current_group = [columns_with_text[i]]
            else:
                current_group.append(columns_with_text[i])
        word_column_groups.append(current_group)
    
    # Draw each word group
    for word_idx, word_columns in enumerate(word_column_groups):
        # Draw all columns in this word
        for x in word_columns:
            column = img_thresh[:, x]
            text_pixels = np.where(column < 250)[0]
            
            if len(text_pixels) > 0:
                segments = []
                start_y = text_pixels[0]
                prev_y = text_pixels[0]
                
                for y in text_pixels[1:]:
                    if y - prev_y > 3:
                        segments.append((start_y, prev_y))
                        start_y = y
                    prev_y = y
                segments.append((start_y, prev_y))
                
                for y_start, y_end in segments:
                    if mode == 'eraser':
                        variables.drawn_frame[y_start:y_end+1, x] = 255
                    else:
                        variables.drawn_frame[y_start:y_end+1, x] = variables.img[y_start:y_end+1, x]
        
        # Position hand at end of word and write frames
        if word_columns:
            hand_coord_x = word_columns[-1]
            column = img_thresh[:, hand_coord_x]
            text_pixels = np.where(column < 250)[0]
            hand_coord_y = text_pixels[len(text_pixels)//2] if len(text_pixels) > 0 else height // 2
            
            if mode == 'static':
                drawn_frame_with_hand = variables.drawn_frame.copy()
            elif mode == 'eraser' and eraser is not None:
                drawn_frame_with_hand = draw_eraser_on_img(
                    variables.drawn_frame.copy(), eraser.copy(),
                    hand_coord_x, hand_coord_y,
                    eraser_mask_inv, eraser_ht, eraser_wd,
                    variables.resize_ht, variables.resize_wd
                )
            else:
                drawn_frame_with_hand = draw_hand_on_img(
                    variables.drawn_frame.copy(), variables.hand,
                    hand_coord_x, hand_coord_y,
                    variables.hand_mask_inv,
                    variables.hand_ht, variables.hand_wd,
                    variables.resize_ht, variables.resize_wd
                )
            
            # Write frames for this word
            for _ in range(word_duration_frames):
                if variables.watermark_path:
                    drawn_frame_with_hand = apply_watermark(
                        drawn_frame_with_hand, variables.watermark_path,
                        variables.watermark_position, variables.watermark_opacity,
                        variables.watermark_scale
                    )
                variables.video_object.write(drawn_frame_with_hand)
                variables.frames_written += 1
            
            # Pause after word
            if pause_after_word > 0:
                for _ in range(pause_after_word):
                    variables.video_object.write(drawn_frame_with_hand)
                    variables.frames_written += 1


def draw_text_handwriting(
    variables, skip_rate=5, mode='draw',
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    text_config=None
):
    """
    Draw text with handwriting animation following character contours.
    Instead of tile-based drawing, this function draws text column-by-column
    from left to right or right to left, top to bottom, simulating natural handwriting.
    
    Args:
        variables: AllVariables object with image data
        skip_rate: Frame skip rate for animation speed
        mode: 'draw' for normal drawing, 'eraser' for eraser mode, 'static' for no animation
        eraser: Eraser image (for eraser mode)
        eraser_mask_inv: Inverted eraser mask (for eraser mode)
        eraser_ht, eraser_wd: Eraser dimensions
        text_config: Text configuration dictionary (optional)
            - draw_mode: 'ltr' (left-to-right, default) or 'rtl' (right-to-left) animation direction
    """
    # Extract draw_mode from text_config (default to 'ltr' for left-to-right)
    draw_mode = 'ltr'
    if text_config:
        draw_mode = text_config.get('draw_mode', 'ltr')
    
    # For eraser mode, start with the full image visible
    if mode == 'eraser':
        variables.drawn_frame[:, :, :] = variables.img
    
    # Convert to grayscale and threshold to find text pixels
    img_thresh = variables.img_thresh.copy()
    
    # Find all columns that contain black pixels (text)
    # We'll process column by column from left to right
    height, width = img_thresh.shape
    
    # Find columns with text content
    columns_with_text = []
    for x in range(width):
        column = img_thresh[:, x]
        if np.any(column < 250):  # Has dark pixels (text)
            columns_with_text.append(x)
    
    if len(columns_with_text) == 0:
        return  # No text to draw
    
    # For each column, find the vertical segments (top to bottom)
    column_segments = []
    for x in columns_with_text:
        column = img_thresh[:, x]
        # Find continuous segments in this column
        text_pixels = np.where(column < 250)[0]
        
        if len(text_pixels) > 0:
            # Group consecutive pixels into segments
            segments = []
            start_y = text_pixels[0]
            prev_y = text_pixels[0]
            
            for y in text_pixels[1:]:
                if y - prev_y > 3:  # Gap detected, start new segment
                    segments.append((start_y, prev_y))
                    start_y = y
                prev_y = y
            
            # Add the last segment
            segments.append((start_y, prev_y))
            
            # Add all segments for this column
            for y_start, y_end in segments:
                column_segments.append((x, y_start, y_end))
    
    # Group segments by line based on y-coordinates
    # This ensures multiline text is written line-by-line instead of column-by-column across all lines
    if len(column_segments) > 0:
        # Find line breaks by detecting significant y-coordinate gaps
        y_centers = sorted(set((seg[1] + seg[2]) // 2 for seg in column_segments))
        
        # Group y_centers into lines (gap threshold is half the average line height)
        lines = []
        current_line = [y_centers[0]]
        
        if len(y_centers) > 1:
            # Calculate average distance between consecutive y_centers
            y_diffs = [y_centers[i+1] - y_centers[i] for i in range(len(y_centers)-1)]
            avg_diff = sum(y_diffs) / len(y_diffs) if y_diffs else 0
            gap_threshold = max(20, avg_diff * 1.5)  # Minimum 20px gap or 1.5x average spacing
            
            for y_center in y_centers[1:]:
                if y_center - current_line[-1] > gap_threshold:
                    # New line detected
                    lines.append(current_line)
                    current_line = [y_center]
                else:
                    current_line.append(y_center)
            
        lines.append(current_line)
        
        # Assign each segment to a line based on its y_center
        def get_line_number(seg):
            y_center = (seg[1] + seg[2]) // 2
            for line_idx, line_y_centers in enumerate(lines):
                if y_center in line_y_centers or any(abs(y_center - ly) <= 5 for ly in line_y_centers):
                    return line_idx
            # Fallback: assign to closest line
            min_dist = float('inf')
            closest_line = 0
            for line_idx, line_y_centers in enumerate(lines):
                for ly in line_y_centers:
                    dist = abs(y_center - ly)
                    if dist < min_dist:
                        min_dist = dist
                        closest_line = line_idx
            return closest_line
        
        # Sort segments: first by line number, then by x coordinate
        # For RTL (right-to-left) mode, sort x in descending order; for LTR (left-to-right), ascending
        if draw_mode == 'rtl':
            # Right to left: reverse x coordinate (higher x values first)
            column_segments.sort(key=lambda seg: (get_line_number(seg), -seg[0], seg[1]))
        else:
            # Left to right (default): normal x coordinate order (lower x values first)
            column_segments.sort(key=lambda seg: (get_line_number(seg), seg[0], seg[1]))
    else:
        # Fallback to original sorting if no segments
        if draw_mode == 'rtl':
            # Right to left: reverse x coordinate
            column_segments.sort(key=lambda seg: (-seg[0], seg[1]))
        else:
            # Left to right (default)
            column_segments.sort(key=lambda seg: (seg[0], seg[1]))
    
    # Initialize animation data if JSON export is enabled
    if variables.export_json:
        variables.animation_data = {
            "drawing_sequence": [],
            "frames_written": []
        }
    
    # Draw each segment
    counter = 0
    for seg_idx, (x, y_start, y_end) in enumerate(column_segments):
        # Draw this vertical segment
        if mode == 'eraser':
            # In eraser mode, erase (set to white) the segment
            variables.drawn_frame[y_start:y_end+1, x] = 255
        else:
            # In draw mode, copy from original image
            variables.drawn_frame[y_start:y_end+1, x] = variables.img[y_start:y_end+1, x]
        
        # Calculate hand position at the middle of the segment
        hand_coord_x = x
        hand_coord_y = (y_start + y_end) // 2
        
        # Draw hand or eraser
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
        # Write frame based on skip rate
        if counter % skip_rate == 0 or seg_idx == len(column_segments) - 1:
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
            
            # Update last hand position for exit animations
            variables.last_hand_x = hand_coord_x
            variables.last_hand_y = hand_coord_y
            
            # Capture animation data if JSON export is enabled
            if variables.export_json:
                frame_data = {
                    "frame_number": len(variables.animation_data["frames_written"]),
                    "segment_drawn": {
                        "x": int(x),
                        "y_start": int(y_start),
                        "y_end": int(y_end)
                    },
                    "hand_position": {
                        "x": int(hand_coord_x),
                        "y": int(hand_coord_y)
                    },
                    "segments_remaining": int(len(column_segments) - seg_idx - 1)
                }
                variables.animation_data["frames_written"].append(frame_data)
        
        # Progress indicator
        if counter % 100 == 0 and seg_idx < len(column_segments) - 1:
            remaining = len(column_segments) - seg_idx
            print(f"Segments restants: {remaining}")
    
    # After drawing all segments, overlay the complete colored image
    # Only overlay where the current layer has content (non-white pixels)
    # This preserves previously drawn layers
    if mode != 'eraser':
        # Create a mask for pixels that belong to the current layer (non-white pixels)
        content_mask = np.any(variables.img < 250, axis=2)
        # Apply the colored image only where there is content
        variables.drawn_frame[content_mask] = variables.img[content_mask]


def draw_flood_fill(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10
):
    """
    Implémente l'animation de remplissage de type "flood fill".
    Identifie les régions connectées et les remplit progressivement avec la main.
    
    Utilise la 8-connectivité pour détecter les régions, ce qui permet de gérer
    correctement les coins et les zones étroites en considérant les voisins diagonaux.
    
    Args:
        variables: AllVariables object with image data
        object_mask: Optional mask to restrict drawing area
        skip_rate: Frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting content pixels
    """
    # Create a grayscale thresholded copy for finding regions
    img_thresh_copy = variables.img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_thresh_copy[object_mask_black_ind] = 255
    
    # Find all content pixels (below threshold = black/dark pixels)
    content_pixels = np.where(img_thresh_copy < black_pixel_threshold)
    
    if len(content_pixels[0]) == 0:
        # No content to fill
        return
    
    # Create a binary mask of content
    binary_mask = (img_thresh_copy < black_pixel_threshold).astype(np.uint8)
    
    # Find connected components (regions) using 8-connectivity
    # 8-connectivity includes diagonal neighbors, which improves fill coverage
    # in corners and narrow areas compared to 4-connectivity (horizontal/vertical only)
    num_labels, labels = cv2.connectedComponents(binary_mask, connectivity=8)
    
    # Collect regions (skip label 0 which is background)
    regions = []
    for label in range(1, num_labels):
        region_pixels = np.where(labels == label)
        if len(region_pixels[0]) > 0:
            # Calculate centroid of region
            centroid_y = int(np.mean(region_pixels[0]))
            centroid_x = int(np.mean(region_pixels[1]))
            regions.append({
                'label': label,
                'pixels': region_pixels,
                'centroid': (centroid_y, centroid_x),
                'size': len(region_pixels[0])
            })
    
    # Sort regions by position (top to bottom, left to right)
    regions.sort(key=lambda r: (r['centroid'][0], r['centroid'][1]))
    
    print(f"  🎨 Flood fill mode: found {len(regions)} regions to fill")
    
    counter = 0
    current_pos = None
    
    for region_idx, region in enumerate(regions):
        region_pixels = region['pixels']
        centroid_y, centroid_x = region['centroid']
        
        # OPTIMIZATION: Reduce animation points for faster rendering
        # For small regions, fill all at once; for large regions, sample fewer points
        num_pixels = len(region_pixels[0])
        
        if num_pixels < 100:
            # Small region: fill all at once (no animation)
            variables.drawn_frame[region_pixels[0], region_pixels[1]] = variables.img[region_pixels[0], region_pixels[1]]
            
            # Show hand at centroid briefly
            drawn_frame_with_hand = draw_hand_on_img(
                variables.drawn_frame.copy(),
                variables.hand,
                centroid_x,
                centroid_y,
                variables.hand_mask_inv,
                variables.hand_ht,
                variables.hand_wd,
                variables.resize_ht,
                variables.resize_wd,
            )
            
            counter += 1
            # Write frame if skip_rate condition is met OR if this is the last region
            if counter % skip_rate == 0 or region_idx == len(regions) - 1:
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
        else:
            # Large region: animate with fewer samples for performance
            FLOOD_FILL_SAMPLES_PER_REGION = 5  # Reduced from 20 for performance
            sample_interval = max(1, num_pixels // FLOOD_FILL_SAMPLES_PER_REGION)
            
            for i in range(0, num_pixels, sample_interval):
                # Get pixel coordinates
                y = region_pixels[0][i]
                x = region_pixels[1][i]
                
                # Fill in all pixels of this region up to current point (vectorized)
                pixels_to_fill = min(i + sample_interval, num_pixels)
                y_coords = region_pixels[0][:pixels_to_fill]
                x_coords = region_pixels[1][:pixels_to_fill]
                
                # Vectorized copy
                variables.drawn_frame[y_coords, x_coords] = variables.img[y_coords, x_coords]
                
                # Position hand at current pixel
                hand_coord_x = x
                hand_coord_y = y
                
                # Draw the hand at this position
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
                # Write frame if skip_rate condition is met OR if this is the last region's last iteration
                is_last_iteration = (region_idx == len(regions) - 1) and (i + sample_interval >= num_pixels)
                if counter % skip_rate == 0 or is_last_iteration:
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
                
                current_pos = (y, x)
            
            # Ensure region is completely filled (vectorized)
            variables.drawn_frame[region_pixels[0], region_pixels[1]] = variables.img[region_pixels[0], region_pixels[1]]
        
        if (region_idx + 1) % 10 == 0:
            print(f"  Régions remplies: {region_idx + 1}/{len(regions)}")
    
    # Write multiple final frames WITHOUT hand to show completed result
    # This ensures the hand disappears and the complete result is visible for sufficient time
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
    
    print(f"  ✅ Flood fill terminé: {len(regions)} régions remplies, {NUM_FINAL_FRAMES} final frames written")


def _process_coloriage_segment_batch(segment_batch, img, is_eraser, background_color):
    """
    Process a batch of coloriage segments in parallel.
    Returns list of segment result dictionaries.
    
    This function is designed to be called by worker threads.
    """
    results = []
    for segment in segment_batch:
        if not segment:
            continue
            
        # Convert segment to numpy arrays for vectorized operations
        segment_array = np.array(segment)
        y_coords = segment_array[:, 0]
        x_coords = segment_array[:, 1]
        
        # Prepare color data
        if is_eraser:
            # Erase: use background color
            colors = np.array([background_color] * len(segment), dtype=np.uint8)
        else:
            # Color: copy from source image
            colors = img[y_coords, x_coords]
        
        # Calculate mid-point for hand position
        mid_idx = len(segment) // 2
        hand_y, hand_x = segment[mid_idx]
        
        results.append({
            'y_coords': y_coords,
            'x_coords': x_coords,
            'colors': colors,
            'pixel_count': len(segment),
            'hand_pos': (hand_x, hand_y)
        })
    
    return results



def draw_coloriage(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10, coloriage_pattern='diagonal',
    is_eraser=False, eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0
):
    """
    Implémente l'animation de coloriage (coloring with hand).
    Remplit l'image progressivement avec les couleurs, comme si on coloriait avec des crayons/marqueurs.
    La main se déplace en suivant un pattern de coloriage (diagonal zigzag, horizontal ou vertical).
    
    Le pattern diagonal organise les pixels en bandes diagonales (où y+x est constant) et alterne
    la direction de coloriage pour créer un effet zigzag naturel.
    Le pattern horizontal organise les pixels en lignes horizontales de gauche à droite, de haut en bas.
    Le pattern vertical organise les pixels en colonnes verticales de haut en bas, de gauche à droite.
    
    Args:
        variables: AllVariables object with image data
        object_mask: Optional mask to restrict drawing area
        skip_rate: Frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting content pixels
        coloriage_pattern: Pattern to use for coloring ('diagonal', 'horizontal', or 'vertical')
        is_eraser: If True, erases content (sets to background color) instead of coloring
        eraser: Eraser image (required if is_eraser is True)
        eraser_mask_inv: Eraser mask inverse (required if is_eraser is True)
        eraser_ht, eraser_wd: Eraser dimensions
    """
    # Validate coloriage_pattern parameter
    valid_patterns = ['diagonal', 'horizontal', 'vertical']
    if coloriage_pattern not in valid_patterns:
        print(f"  ⚠️ Invalid coloriage_pattern '{coloriage_pattern}', using 'diagonal' instead")
        print(f"     Valid patterns: {', '.join(valid_patterns)}")
        coloriage_pattern = 'diagonal'
    
    # Create a grayscale thresholded copy for finding content
    img_thresh_copy = variables.img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_thresh_copy[object_mask_black_ind] = 255
    
    # Find all content pixels (below threshold = black/dark pixels)
    content_pixels = np.where(img_thresh_copy < black_pixel_threshold)
    
    if len(content_pixels[0]) == 0:
        # No content to color
        return
    
    mode_name = "Gommage (remplissage)" if is_eraser else "Coloriage"
    print(f"  🎨 {mode_name} mode: {len(content_pixels[0])} pixels à traiter")
    print(f"  🎨 Pattern: {coloriage_pattern}")
    
    # Create a list of pixel coordinates organized by pattern
    pixel_coords = list(zip(content_pixels[0], content_pixels[1]))
    
    if coloriage_pattern == 'horizontal':
        # Group pixels by horizontal rows
        horizontal_bands = {}
        for y, x in pixel_coords:
            if y not in horizontal_bands:
                horizontal_bands[y] = []
            horizontal_bands[y].append((y, x))
        
        # Sort rows by y coordinate (top to bottom)
        sorted_rows = sorted(horizontal_bands.keys())
        
        # Create bands sorted left to right
        bands = []
        for y_coord in sorted_rows:
            row_pixels = horizontal_bands[y_coord]
            # Sort pixels left to right (by x ascending)
            row_pixels.sort(key=lambda p: p[1])
            bands.append(row_pixels)
        
        print(f"  📊 Organisé en {len(bands)} lignes horizontales")
    elif coloriage_pattern == 'vertical':
        # Group pixels by vertical columns
        vertical_bands = {}
        for y, x in pixel_coords:
            if x not in vertical_bands:
                vertical_bands[x] = []
            vertical_bands[x].append((y, x))
        
        # Sort columns by x coordinate (left to right)
        sorted_columns = sorted(vertical_bands.keys())
        
        # Create bands sorted top to bottom
        bands = []
        for x_coord in sorted_columns:
            column_pixels = vertical_bands[x_coord]
            # Sort pixels top to bottom (by y ascending)
            column_pixels.sort(key=lambda p: p[0])
            bands.append(column_pixels)
        
        print(f"  📊 Organisé en {len(bands)} colonnes verticales")
    else:
        # Default: diagonal pattern (zigzag)
        # Group pixels by diagonal bands
        # Each diagonal band has pixels where y+x is constant
        diagonal_bands = {}
        for y, x in pixel_coords:
            diagonal_index = y + x
            if diagonal_index not in diagonal_bands:
                diagonal_bands[diagonal_index] = []
            diagonal_bands[diagonal_index].append((y, x))
        
        # Sort diagonal bands by index (top-left to bottom-right)
        sorted_diagonals = sorted(diagonal_bands.keys())
        
        # Create zigzag pattern by alternating sort direction within each diagonal
        bands = []
        for i, diag_idx in enumerate(sorted_diagonals):
            diagonal_pixels = diagonal_bands[diag_idx]
            
            # Zigzag: alternate between ascending and descending order
            if i % 2 == 0:
                # Even diagonals: sort top-left to bottom-right (by y ascending)
                diagonal_pixels.sort(key=lambda p: p[0])
            else:
                # Odd diagonals: sort bottom-right to top-left (by y descending)
                diagonal_pixels.sort(key=lambda p: p[0], reverse=True)
            
            bands.append(diagonal_pixels)
        
        print(f"  📊 Organisé en {len(bands)} bandes diagonales (zigzag)")
    
    counter = 0
    total_pixels_colored = 0
    
    # IMPROVED: Balance between performance and visual quality
    # Significantly increased segment sizes for much faster rendering
    # while maintaining smooth, realistic animation
    if is_eraser:
        COLORIAGE_MIN_SEGMENT_SIZE = 30   # Larger segments for faster erasing
        COLORIAGE_SEGMENTS_PER_BAND = 25  # Fewer segments = faster rendering
    else:
        COLORIAGE_MIN_SEGMENT_SIZE = 25  # Increased for faster coloring
        COLORIAGE_SEGMENTS_PER_BAND = 10  # Significantly reduced for speed
    
    # MULTI-THREADING: Determine optimal number of workers for coloriage
    num_workers = min(4, multiprocessing.cpu_count())
    print(f"  🚀 Multi-threading enabled: {num_workers} workers for coloriage")
    
    # Get background color for eraser mode
    bg_color = getattr(variables, 'background_color', None)
    if bg_color is None:
        bg_color = [255, 255, 255]  # Default to white
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        for band_idx, band in enumerate(bands):
            # Calculate how many segments to break this band into
            band_size = len(band)
            segment_size = max(COLORIAGE_MIN_SEGMENT_SIZE, band_size // COLORIAGE_SEGMENTS_PER_BAND)
            
            # Create all segments for this band
            segments = []
            for segment_start in range(0, band_size, segment_size):
                segment_end = min(segment_start + segment_size, band_size)
                segments.append(band[segment_start:segment_end])
            
            # Skip empty segments
            segments = [s for s in segments if s]
            
            if not segments:
                continue
            
            # Process segments in parallel
            future = executor.submit(
                _process_coloriage_segment_batch,
                segments,
                variables.img,
                is_eraser,
                bg_color
            )
            
            # Get results (blocks until batch is complete)
            batch_results = future.result()
            
            # Apply results to drawn_frame sequentially (thread-safe)
            for result in batch_results:
                # Apply colors
                variables.drawn_frame[result['y_coords'], result['x_coords']] = result['colors']
                total_pixels_colored += result['pixel_count']
                
                # Get hand position
                hand_coord_x, hand_coord_y = result['hand_pos']
                
                # Draw the hand (or eraser) at this position
                if is_eraser and eraser is not None:
                    eraser_draw_x = hand_coord_x - (eraser_wd // 2)
                    eraser_draw_y = hand_coord_y - eraser_ht
                    
                    drawn_frame_with_hand = draw_eraser_on_img(
                        variables.drawn_frame.copy(),
                        eraser,
                        eraser_draw_x,
                        eraser_draw_y,
                        eraser_mask_inv,
                        eraser_ht,
                        eraser_wd,
                        variables.resize_ht,
                        variables.resize_wd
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
                # OPTIMIZATION: Write frames based on mode
                # Significantly reduced frame writes for faster rendering while maintaining realistic appearance
                if is_eraser:
                    adjusted_skip_rate = 30  # Balance ultra-smooth motion with speed
                else:
                    # Doubled skip rate for faster coloring (fewer frames = faster render)
                    adjusted_skip_rate = max(2, skip_rate)  # Reduced frame frequency
                # Write frame if skip_rate condition is met OR if this is the last band's last segment
                is_last_segment = (band_idx == len(bands) -1) and (result == batch_results[-1])
                if counter % adjusted_skip_rate == 0 or is_last_segment:
                    # Apply watermark if specified
                    if variables.watermark_path:
                        drawn_frame_with_hand = apply_watermark(
                            drawn_frame_with_hand,
                            variables.watermark_path,
                            variables.watermark_position,
                            variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    
                    # CACHING: Use smart write to skip duplicate frames
                    write_frame_smart(variables, drawn_frame_with_hand)
                    
                    # Update last hand position for exit animations
                    variables.last_hand_x = hand_coord_x
                    variables.last_hand_y = hand_coord_y
        
        # Progress reporting (less frequent for performance)
        if (band_idx + 1) % 50 == 0:
            progress = (total_pixels_colored / len(pixel_coords)) * 100
            print(f"  Coloriage: {progress:.1f}% ({total_pixels_colored}/{len(pixel_coords)} pixels)")
    
    # Write multiple final frames WITHOUT hand to show completed result
    # This ensures the hand disappears and the complete result is visible for sufficient time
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
    
    print(f"  ✅ Coloriage terminé: {total_pixels_colored} pixels coloriés, {NUM_FINAL_FRAMES} final frames written")


def draw_eraser_zigzag(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10,
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0
):
    """
    Implémente l'animation d'effacement avec effet zigzag (comme coloriage diagonal).
    Efface l'image progressivement en suivant un pattern diagonal zigzag.
    Utilise l'image de la gomme si fournie, sinon utilise la main.
    
    Args:
        variables: AllVariables object with image data
        object_mask: Optional mask to restrict erasing area
        skip_rate: Frame skip rate for animation speed
        black_pixel_threshold: Threshold for detecting content pixels
        eraser: Eraser image (optional)
        eraser_mask_inv: Inverse mask of the eraser (optional)
        eraser_ht: Eraser height (optional)
        eraser_wd: Eraser width (optional)
    """
    # Do NOT reset the canvas to variables.img.
    # We want to erase what is ALREADY on the canvas (drawn by previous layers).
    # So we keep variables.drawn_frame as is.
    
    # Create a grayscale thresholded copy for finding content
    img_thresh_copy = variables.img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_thresh_copy[object_mask_black_ind] = 255
    
    # Find all content pixels (below threshold = black/dark pixels)
    content_pixels = np.where(img_thresh_copy < black_pixel_threshold)
    
    if len(content_pixels[0]) == 0:
        # No content detected.
        # If eraser mode is used with a white shape (invisible), we might want to fallback to full image?
        # But for now, let's assume the user provides a visible shape to define the erase area.
        print("  ⚠️ Eraser zigzag: No content pixels found to erase. Make sure the eraser layer has a visible color (e.g. black).")
        return
    
    # Calculate Bounding Box of the content
    min_y, max_y = np.min(content_pixels[0]), np.max(content_pixels[0])
    min_x, max_x = np.min(content_pixels[1]), np.max(content_pixels[1])
    
    # Add some padding
    padding = 20
    min_y = max(0, min_y - padding)
    max_y = min(variables.img_ht, max_y + padding)
    min_x = max(0, min_x - padding)
    max_x = min(variables.img_wd, max_x + padding)
    
    width = max_x - min_x
    height = max_y - min_y
    
    print(f"  🧹 Eraser zigzag mode: Wiping area {width}x{height} at ({min_x}, {min_y})")
    
    # Determine wipe parameters
    # Use eraser size if available, otherwise default
    wipe_height = eraser_ht if eraser_ht > 0 else 50
    wipe_step = max(5, wipe_height // 4) # Overlap strips
    
    # Generate zig-zag path with natural sine wave motion
    # We move in horizontal strips from top to bottom
    path_points = []
    
    current_y = min_y
    direction = 1 # 1 for Right, -1 for Left
    
    # Parameters for natural motion
    sine_amplitude = 20  # Height of the wave
    sine_frequency = 0.05 # Frequency of the wave
    
    while current_y < max_y:
        # Define start and end X for this strip
        start_x = min_x if direction == 1 else max_x
        end_x = max_x if direction == 1 else min_x
        
        # Generate points for this strip
        # Step size for horizontal movement
        h_step = 10 * direction
        
        # Create range of X values
        if direction == 1:
            x_values = range(start_x, end_x, 10)
        else:
            x_values = range(start_x, end_x, -10)
            
        for x in x_values:
            # Add sine wave offset to Y
            # We use x as the input for the sine wave
            y_offset = int(sine_amplitude * np.sin(x * sine_frequency))
            
            # Ensure we stay within bounds (clamping not strictly necessary as we draw on canvas, but good for safety)
            y_pos = current_y + y_offset
            
            path_points.append((x, y_pos))
            
        # Move down
        current_y += wipe_step
        direction *= -1 # Switch direction
        
    print(f"  📊 Generated {len(path_points)} wipe points")
    
    counter = 0
    
    # Process the path
    for i, (x, y) in enumerate(path_points):
        # Erase a patch at the current position
        # If we have an eraser image, use its size. Otherwise default circle.
        erase_radius = max(20, min(eraser_wd, eraser_ht) // 2) if eraser_wd > 0 else 30
        
        # Erase on the canvas (set to background color)
        # We erase a circle or rectangle around the center point
        bg_color = getattr(variables, 'background_color', None)
        if bg_color is None:
            bg_color = (255, 255, 255)  # Default to white if not set
        cv2.circle(variables.drawn_frame, (x, y), erase_radius, bg_color, -1)
        
        # Draw the hand/eraser
        if eraser is not None:
             drawn_frame_with_hand = draw_eraser_on_img(
                variables.drawn_frame.copy(),
                eraser.copy(),
                x,
                y,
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
                x,
                y,
                variables.hand_mask_inv,
                variables.hand_ht,
                variables.hand_wd,
                variables.resize_ht,
                variables.resize_wd,
            )
        
        counter += 1
        if counter % skip_rate == 0 or i == len(path_points) - 1:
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
        
        # Progress reporting
        if (band_idx + 1) % 20 == 0:
            progress = (total_pixels_erased / len(pixel_coords)) * 100
            print(f"  Eraser: {progress:.1f}% ({total_pixels_erased}/{len(pixel_coords)} pixels)")
    
    # Write multiple final frames WITHOUT hand to show completed result
    # This ensures the hand disappears and the complete result is visible for sufficient time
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
    
    print(f"  ✅ Effacement zigzag terminé: {total_pixels_erased} pixels effacés, {NUM_FINAL_FRAMES} final frames written")


def _draw_circle_at_point(px, py, cap_radius, variables, drawn_points, force_draw=False):
    """
    Fonction helper pour dessiner un cercle avec rayon augmenté à un point donné.
    Utilisée pour assurer une couverture complète aux points pen_up.
    
    Args:
        px, py: Coordonnées du point central
        cap_radius: Rayon du cercle à dessiner
        variables: Objet AllVariables contenant les données d'image
        drawn_points: Ensemble des points déjà dessinés (sera mis à jour)
        force_draw: Si True, dessine tout le cercle même si pas de contenu (pour pen_up)
    """
    y_range = np.arange(max(0, py - cap_radius),
                        min(variables.resize_ht, py + cap_radius + 1))
    x_range = np.arange(max(0, px - cap_radius),
                        min(variables.resize_wd, px + cap_radius + 1))
    
    # Créer des grilles de coordonnées
    yy, xx = np.meshgrid(y_range, x_range, indexing='ij')
    
    # Créer un masque circulaire pour un dessin plus naturel
    distances = np.sqrt((xx - px)**2 + (yy - py)**2)
    circle_mask = distances <= cap_radius
    
    if force_draw:
        # Pour les pen_up, dessiner TOUT le cercle pour assurer une connexion solide
        # Mais seulement là où il y a du contenu proche (dans un rayon plus large)
        search_radius = cap_radius + 3  # Chercher le contenu dans un rayon plus large
        y_search = np.arange(max(0, py - search_radius),
                            min(variables.resize_ht, py + search_radius + 1))
        x_search = np.arange(max(0, px - search_radius),
                            min(variables.resize_wd, px + search_radius + 1))
        
        # Vérifier s'il y a du contenu dans la zone de recherche
        has_nearby_content = np.any(variables.img_thresh[y_search[0]:y_search[-1]+1, 
                                                         x_search[0]:x_search[-1]+1] < PATH_FOLLOW_PIXEL_THRESHOLD)
        
        if has_nearby_content:
            # Il y a du contenu proche, dessiner tout le cercle
            final_mask = circle_mask
            content_y = yy[final_mask]
            content_x = xx[final_mask]
            
            # Copier les couleurs directement depuis l'image originale pour une fidélité maximale
            # Cela préserve tous les détails et nuances de couleur de l'image d'origine
            variables.drawn_frame[content_y, content_x] = variables.img[content_y, content_x]
            
            # Mettre à jour les points dessinés
            for ly, lx in zip(content_y, content_x):
                drawn_points.add((lx, ly))
        else:
            # Pas de contenu proche, ne rien dessiner
            pass
    else:
        # Comportement normal: dessiner seulement les pixels avec contenu
        is_content = variables.img_thresh[yy, xx] < PATH_FOLLOW_PIXEL_THRESHOLD
        final_mask = circle_mask & is_content
        
        # Dessiner les pixels de contenu dans le cercle
        content_y = yy[final_mask]
        content_x = xx[final_mask]
        variables.drawn_frame[content_y, content_x] = variables.img[content_y, content_x]
        
        # Mettre à jour les points dessinés
        for ly, lx in zip(content_y, content_x):
            drawn_points.add((lx, ly))


def draw_path_follow(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10,
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0,
    jitter_amount=PATH_FOLLOW_DEFAULT_JITTER,
    speed_variation=PATH_FOLLOW_DEFAULT_SPEED_VARIATION,
    point_sampling=PATH_FOLLOW_DEFAULT_SAMPLING,
    path_config=None,
    reveal_mode=False,
    reveal_radius=PATH_FOLLOW_DEFAULT_REVEAL_RADIUS,
    final_fill_color=None,
    apply_final_fill=True,
    stroke_color=(0, 0, 0),
    svg_path=None):
    """
    Anime le dessin en suivant les points du tracé séquentiellement avec un mouvement naturel de la main.

    Implémente une animation point par point où la main/objet se déplace d'un point
    à l'autre, simulant un vrai dessin à la main.

    Args:
        variables: Objet AllVariables contenant les données d'image
        object_mask: Masque optionnel pour limiter le dessin à une région spécifique
        skip_rate: Taux de saut de frames de base pour la vitesse d'animation
        black_pixel_threshold: Seuil pour détecter les pixels dessinés
        eraser: Image de la gomme (pour le mode gomme)
        eraser_mask_inv: Masque inversé de la gomme (pour le mode gomme)
        eraser_ht, eraser_wd: Dimensions de la gomme
        jitter_amount: Quantité de décalage aléatoire pour un mouvement naturel (pixels)
        speed_variation: Variation de la vitesse de dessin (0-1, où 0.2 = 20% de variation)
        point_sampling: Échantillonner chaque Nième point (1=tous, 2=un sur deux, etc.)
        path_config: Optional[Union[dict, list]] avec points de tracé prédéfinis
            (ex: {"points": [{"x": 12, "y": 30}, ...]} ou [{"x": 12, "y": 30}, ...])
        reveal_mode: Si True, révèle l'image SVG originale au lieu de tracer (défaut: False)
        reveal_radius: Rayon du cercle de révélation en pixels (défaut: PATH_FOLLOW_DEFAULT_REVEAL_RADIUS)
        final_fill_color: Couleur de remplissage finale (BGR tuple ou None pour utiliser l'image originale)
        apply_final_fill: Si True, applique le remplissage final; si False, reste transparent (défaut: True)
        stroke_color: Couleur du trait pendant le tracé (BGR tuple, défaut: (0, 0, 0) = noir)
    """
    # Vérifier si nous avons des points de tracé prédéfinis dans la config
    pen_up_markers = set()  # Suivre les indices où le crayon doit être levé (ruptures de tracé)
    closing_info = {}  # Dictionnaire pour stocker les infos de fermeture: idx -> (segment_start_point, is_closed)
    if path_config:
        # Support des deux formats: tableau directement ou objet avec clé 'points'
        try:
            if isinstance(path_config, list):
                # Format tableau direct: [{"x": 1, "y": 2}, ...]
                print(f"  🎨 Mode suivi de tracé: utilisation des points prédéfinis (format tableau)...")
                path_points = []
                segment_start_idx = 0  # Track where each segment begins
                for i, p in enumerate(path_config):
                    path_points.append((int(round(p['x'])), int(round(p['y']))))
                    # DEBUG: Afficher les flags du point
                    print(f"    🔍 Point {i}: x={p['x']:.1f}, y={p['y']:.1f}, pen_up={p.get('pen_up', False)}, is_closed={p.get('is_closed', False)}")
                    # Vérifier le marqueur pen_up pour détecter les ruptures de tracé
                    if p.get('pen_up', False):
                        # Stocker les infos de fermeture pour ce point
                        is_closed = p.get('is_closed', False)
                        closing_info[len(path_points) - 1] = (path_points[segment_start_idx], is_closed)
                        
                        if is_closed and segment_start_idx < len(path_points) - 1:
                            print(f"    🔒 Fermeture détectée: point {len(path_points)-1} ferme vers {path_points[segment_start_idx]}")
                        
                        # Marquer ce point comme pen_up
                        pen_up_markers.add(len(path_points) - 1)
                        # Le prochain point sera le début d'un nouveau segment
                        segment_start_idx = len(path_points)
                print(f"  📍 Utilisation de {len(path_points)} points de tracé prédéfinis")
                if pen_up_markers:
                    print(f"  ✂️  Détection de {len(pen_up_markers)} ruptures de tracé (levées de crayon)")
            elif isinstance(path_config, dict) and 'points' in path_config:
                # Format objet: {"points": [{"x": 1, "y": 2}, ...]}
                print(f"  🎨 Mode suivi de tracé: utilisation des points prédéfinis (format objet)...")
                path_points = []
                segment_start_idx = 0  # Track where each segment begins
                for i, p in enumerate(path_config['points']):
                    path_points.append((int(round(p['x'])), int(round(p['y']))))
                    # Vérifier le marqueur pen_up pour détecter les ruptures de tracé
                    if p.get('pen_up', False):
                        # Stocker les infos de fermeture pour ce point
                        is_closed = p.get('is_closed', False)
                        closing_info[len(path_points) - 1] = (path_points[segment_start_idx], is_closed)
                        
                        if is_closed and segment_start_idx < len(path_points) - 1:
                            print(f"    🔒 Fermeture détectée: point {len(path_points)-1} ferme vers {path_points[segment_start_idx]}")
                        
                        # Marquer ce point comme pen_up
                        pen_up_markers.add(len(path_points) - 1)
                        # Le prochain point sera le début d'un nouveau segment
                        segment_start_idx = len(path_points)
                print(f"  📍 Utilisation de {len(path_points)} points de tracé prédéfinis")
                if pen_up_markers:
                    print(f"  ✂️  Détection de {len(pen_up_markers)} ruptures de tracé (levées de crayon)")
            else:
                # Format invalide, basculer vers l'extraction d'image
                print(f"  ⚠️ Format path_config invalide (reçu {type(path_config).__name__}), retour à l'extraction d'image")
                path_config = None
        except (KeyError, TypeError):
            # Données de point malformées (clés 'x' ou 'y' manquantes, ou mauvais type)
            print(f"  ⚠️ Données path_config malformées - chaque point doit avoir des coordonnées 'x' et 'y', retour à l'extraction d'image")
            path_config = None
    if not path_config:
        print(f"  🎨 Mode suivi de tracé: extraction des points depuis l'image...")
        pen_up_markers = set()  # Pas de ruptures de tracé lors de l'extraction depuis l'image
        
        # Extract path points from drawing contours for point-by-point animation
        # Apply mask if provided
        img_to_process = variables.img_thresh.copy()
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
        
        # Sample points based on sampling_rate (point_sampling parameter)
        if point_sampling > 1:
            path_points = path_points[::point_sampling]
        
        # Sort points to create a drawing path (left to right, top to bottom)
        # Group by vertical bands (PATH_FOLLOW_VERTICAL_BAND_SIZE pixels each),
        # then sort horizontally within each band for natural drawing order
        path_points.sort(key=lambda p: (p[1] // PATH_FOLLOW_VERTICAL_BAND_SIZE, p[0]))

        if len(path_points) == 0:
            print("  ⚠️ Aucun point de tracé trouvé")
            return

        print(f"  📍 {len(path_points)} points de tracé trouvés à suivre")

    # Initialiser les données d'animation si l'export JSON est activé
    if variables.export_json:
        variables.animation_data = {
            "drawing_sequence": [],
            "frames_written": [],
            "path_points": [[int(p[0]), int(p[1])] for p in path_points]
        }

    # Mode révélation : créer un masque alpha pour révéler progressivement l'image SVG originale
    reveal_mask = None
    if reveal_mode:
        print(f"  ✨ Mode révélation activé (rayon: {reveal_radius}px)")
        # Créer un masque alpha initialement noir (noir = masqué, blanc = révélé)
        reveal_mask = np.zeros((variables.resize_ht, variables.resize_wd), dtype=np.uint8)

    # Pour chaque point de tracé, dessiner progressivement et déplacer la main
    counter = 0
    drawn_points = set()  # Suivre les points déjà dessinés
    prev_point = None  # Suivre le point précédent pour le dessin de ligne

    # Réutiliser un seul buffer de masque de ligne pour l'efficacité (éviter les allocations répétées)
    # Note: On utilise la taille complète de l'image plutôt que des boîtes englobantes pour la simplicité
    # et parce que line_mask.fill(0) est très rapide (O(n) memset) et le masque est réutilisé
    line_mask = np.zeros_like(variables.img_thresh)
    
    # Calculer le rayon augmenté pour les extrémités (pen_up)
    cap_radius = PATH_FOLLOW_DRAW_RADIUS + PATH_FOLLOW_CAP_RADIUS_BUFFER

    for idx, (px, py) in enumerate(path_points):
        # CHECK PEN_UP MARKERS FIRST - before duplicate point check
        # This ensures is_closed processing happens even if the point is a duplicate
        point_needs_pen_up = idx in pen_up_markers
        point_has_closing = idx in closing_info
        
        # Ignorer si déjà dessiné, MAIS traiter quand même les pen_up markers pour ce point
        if (px, py) in drawn_points:
            # Même si on skip le dessin, on doit traiter les marqueurs pen_up
            # pour éviter de dessiner des lignes indésirables vers le prochain segment
            # ET pour traiter les lignes de fermeture
            if point_needs_pen_up:
                # Check for closing line before resetting prev_point
                if point_has_closing:
                    print(f"    ✂️  Pen up at duplicate point {idx} - checking for closing line")
                    segment_start_point, is_closed = closing_info[idx]
                    print(f"    🔍 is_closed={is_closed}, segment_start_point={segment_start_point}")
                    if is_closed:
                        # Draw closing line even though this point is duplicate
                        closing_end = segment_start_point
                        closing_start = prev_point if prev_point is not None else path_points[idx]
                        
                        # Ensure we have a valid closing line (non-zero length)
                        if closing_start != closing_end:
                            print(f"    🔒 Dessin de la ligne de fermeture de {closing_start} vers {closing_end}")
                            
                            # Nettoyer et réutiliser le buffer de masque de ligne pour la fermeture
                            line_mask.fill(0)
                            # Use 1px thickness for closing lines to avoid visual prominence
                            cv2.line(line_mask, closing_start, closing_end, 255, thickness=PATH_FOLLOW_DRAW_RADIUS, lineType=cv2.LINE_AA)
                            
                            # Trouver tous les pixels le long de la ligne de fermeture
                            close_pixels_y, close_pixels_x = np.where(line_mask > 0)
                            
                            # Créer des masques pour vérification des limites
                            close_in_bounds = ((close_pixels_x >= 0) & (close_pixels_x < variables.resize_wd) &
                                               (close_pixels_y >= 0) & (close_pixels_y < variables.resize_ht))
                            
                            # Obtenir les coordonnées valides
                            close_valid_y = close_pixels_y[close_in_bounds]
                            close_valid_x = close_pixels_x[close_in_bounds]
                            
                            # Vérifier quels pixels font partie du dessin (vectorisé)
                            close_is_content = variables.img_thresh[close_valid_y, close_valid_x] < PATH_FOLLOW_PIXEL_THRESHOLD

                            # Copier les couleurs directement depuis l'image originale pour une fidélité maximale
                            # Si la ligne de fermeture recoupe du contenu original, copier pixel par pixel;
                            # sinon, tenter de prélever une couleur des pixels déjà dessinés (drawn_frame)
                            # près du point de départ. En dernier recours, utiliser le noir.
                            if np.any(close_is_content):
                                # Copier les couleurs directement depuis l'image originale pour rester fidèle pixel par pixel
                                variables.drawn_frame[close_valid_y, close_valid_x] = variables.img[close_valid_y, close_valid_x]
                                print(f"    ✅ Ligne de fermeture dessinée avec couleurs originales (fidélité pixel par pixel)")
                            else:
                                # Chercher une couleur dans les pixels déjà dessinés près du point de départ du segment
                                # (closing_start), car c'est là où le tracé commence et a déjà été dessiné
                                cx, cy = int(closing_start[0]), int(closing_start[1])
                                found_color = None
                                radius_search = 15  # Rayon de recherche augmenté pour mieux trouver les pixels dessinés
                                h, w = variables.drawn_frame.shape[:2]
                                for r in range(1, radius_search + 1):
                                    x0 = max(0, cx - r)
                                    x1 = min(w - 1, cx + r)
                                    y0 = max(0, cy - r)
                                    y1 = min(h - 1, cy + r)
                                    region = variables.drawn_frame[y0:y1+1, x0:x1+1]
                                    if region.size == 0:
                                        continue
                                    # Trouver pixel non-blanc (déjà dessiné)
                                    mask_nonwhite = np.any(region < 250, axis=2)
                                    if np.any(mask_nonwhite):
                                        coords = np.where(mask_nonwhite)
                                        ry, rx = coords[0][0], coords[1][0]
                                        found_color = region[ry, rx]
                                        break
                                if found_color is not None:
                                    close_content_color = found_color.astype(np.uint8)
                                else:
                                    # Fallback: noir
                                    close_content_color = np.array([0, 0, 0], dtype=np.uint8)
                                
                                # Appliquer la couleur sur tous les pixels de la ligne de fermeture (force draw)
                                variables.drawn_frame[close_valid_y, close_valid_x] = close_content_color
                                print(f"    ✅ Ligne de fermeture dessinée avec couleur RGB{tuple(reversed(close_content_color))}")

                            # Ajouter des cercles aux extrémités pour des coins arrondis (line join)
                            # Rayon du cercle = 1 pixel (même épaisseur que la ligne de fermeture)
                            for endpoint in [closing_start, closing_end]:
                                ep_x, ep_y = int(endpoint[0]), int(endpoint[1])
                                # Créer un petit cercle au point de jonction
                                cap_mask = np.zeros_like(line_mask)
                                cv2.circle(cap_mask, (ep_x, ep_y), 1, 255, -1, cv2.LINE_AA)
                                cap_y, cap_x = np.where(cap_mask > 0)
                                cap_bounds = ((cap_x >= 0) & (cap_x < variables.resize_wd) &
                                             (cap_y >= 0) & (cap_y < variables.resize_ht))
                                cap_valid_y = cap_y[cap_bounds]
                                cap_valid_x = cap_x[cap_bounds]
                                # Copier les couleurs depuis l'image originale pour rester fidèle
                                variables.drawn_frame[cap_valid_y, cap_valid_x] = variables.img[cap_valid_y, cap_valid_x]

                            # Mettre à jour les points dessinés
                            for ly, lx in zip(close_valid_y, close_valid_x):
                                drawn_points.add((lx, ly))
                
                prev_point = None
            continue

        # Lever le crayon seulement si c'est le premier point
        should_lift_pen = (prev_point is None)

        # MODE RÉVÉLATION : Dessiner des traits noirs pendant le tracé, l'image sera révélée à la fin
        if reveal_mode:
            # Mettre à jour le masque de révélation pour tracer les zones dessinées
            # On suit le tracé point par point et on enregistre ces zones
            if prev_point is not None and not should_lift_pen:
                # Dessiner une ligne entre les deux points dans le masque
                prev_px, prev_py = prev_point
                # Créer une ligne épaisse dans le masque (épaisseur = reveal_radius * 2)
                cv2.line(reveal_mask, (prev_px, prev_py), (px, py), 255, thickness=reveal_radius * 2, lineType=cv2.LINE_AA)
                # Dessiner un trait avec la couleur spécifiée sur la frame pendant le tracé
                cv2.line(variables.drawn_frame, (prev_px, prev_py), (px, py), stroke_color, thickness=reveal_radius * 2, lineType=cv2.LINE_AA)
                # Ajouter un cercle au point de jonction pour des coins arrondis (line join)
                cv2.circle(reveal_mask, (px, py), reveal_radius, 255, -1, cv2.LINE_AA)
                cv2.circle(variables.drawn_frame, (px, py), reveal_radius, stroke_color, -1, cv2.LINE_AA)
            else:
                # Premier point ou après pen_up : dessiner un cercle
                cv2.circle(reveal_mask, (px, py), reveal_radius, 255, -1, cv2.LINE_AA)
                # Dessiner un cercle avec la couleur spécifiée sur la frame pendant le tracé
                cv2.circle(variables.drawn_frame, (px, py), reveal_radius, stroke_color, -1, cv2.LINE_AA)
            
            # Marquer ce point comme traité
            drawn_points.add((px, py))
        else:
            # MODE CLASSIQUE : Dessiner une ligne continue du point précédent au point actuel
            # Toujours dessiner si on a un point précédent (crayon posé)
            if prev_point is not None and not should_lift_pen:
                # Dessiner une ligne entre le point précédent et le point actuel avec cv2.line
                # Cela crée des lignes continues lisses au lieu de points en pointillés
                prev_px, prev_py = prev_point

                # Nettoyer et réutiliser le buffer de masque de ligne
                line_mask.fill(0)
                cv2.line(line_mask, (prev_px, prev_py), (px, py), 255, thickness=PATH_FOLLOW_DRAW_RADIUS * 2, lineType=cv2.LINE_AA)

                # Trouver tous les pixels le long de la ligne
                line_pixels_y, line_pixels_x = np.where(line_mask > 0)

                # Créer des masques pour vérification des limites
                in_bounds = ((line_pixels_x >= 0) & (line_pixels_x < variables.resize_wd) &
                             (line_pixels_y >= 0) & (line_pixels_y < variables.resize_ht))

                # Obtenir les coordonnées valides
                valid_y = line_pixels_y[in_bounds]
                valid_x = line_pixels_x[in_bounds]

                # Vérifier quels pixels font partie du dessin (vectorisé)
                is_content = variables.img_thresh[valid_y, valid_x] < PATH_FOLLOW_PIXEL_THRESHOLD

                # Pour assurer une ligne continue, dessiner TOUS les pixels de la ligne
                # et copier les couleurs directement depuis l'image originale pour une fidélité maximale
                if np.any(is_content):
                    # Copier les couleurs directement depuis l'image originale pour rester fidèle pixel par pixel
                    # Cela préserve tous les détails et nuances de couleur de l'image d'origine
                    variables.drawn_frame[valid_y, valid_x] = variables.img[valid_y, valid_x]
                    
                    # Ajouter un cercle au point de jonction pour des coins arrondis (line join)
                    # On copie les couleurs directement depuis l'image originale pour rester fidèle
                    junction_mask = np.zeros_like(line_mask)
                    cv2.circle(junction_mask, (px, py), PATH_FOLLOW_DRAW_RADIUS, 255, -1, cv2.LINE_AA)
                    junction_y, junction_x = np.where(junction_mask > 0)
                    junction_bounds = ((junction_x >= 0) & (junction_x < variables.resize_wd) &
                                      (junction_y >= 0) & (junction_y < variables.resize_ht))
                    junction_valid_y = junction_y[junction_bounds]
                    junction_valid_x = junction_x[junction_bounds]
                    # Copier les couleurs depuis l'image originale pour rester fidèle à l'image
                    variables.drawn_frame[junction_valid_y, junction_valid_x] = variables.img[junction_valid_y, junction_valid_x]
                    
                    # Mettre à jour l'ensemble des points dessinés
                    for ly, lx in zip(valid_y, valid_x):
                        drawn_points.add((lx, ly))
                    for jy, jx in zip(junction_valid_y, junction_valid_x):
                        drawn_points.add((jx, jy))
                else:
                    # Pas de contenu sur cette ligne, ne rien dessiner
                    pass
            else:
                # Pour le premier point (ou après pen_up), dessiner un cercle avec rayon augmenté
                # pour assurer une bonne couverture au début du segment
                # Utiliser force_draw=True pour garantir une connexion solide
                _draw_circle_at_point(px, py, cap_radius, variables, drawn_points, force_draw=True)

        # Mettre à jour prev_point pour continuer le dessin
        if not reveal_mode:
            # Mode classique : mettre à jour prev_point normalement
            prev_point = (px, py)
            # Note: pas besoin d'ajouter (px, py) à drawn_points ici car _draw_circle_at_point() l'a déjà fait
        else:
            # Mode révélation : toujours mettre à jour prev_point pour la révélation continue
            prev_point = (px, py)
        
        # Vérifier si on doit lever le crayon APRÈS ce point
        # Cela garantit que la ligne VERS ce point est complètement dessinée d'abord
        if idx in pen_up_markers:
            print(f"    ✂️  Pen up at point {idx}")
            # Vérifier si ce point nécessite une fermeture
            if idx in closing_info:
                print(f"    🔍 Found closing_info for point {idx}")
                segment_start_point, is_closed = closing_info[idx]
                print(f"    🔍 is_closed={is_closed}, segment_start_point={segment_start_point}")
                if is_closed:
                    # Use prev_point (the actual last drawn point) as the line start when available.
                    # Some path data can make path_points[idx] equal to the segment start which
                    # produces a zero-length closing line and leaves a small gap. Using prev_point
                    # connects the visible last pixel to the segment start and avoids the hole.
                    closing_end = segment_start_point
                    closing_start = prev_point if prev_point is not None else path_points[idx]

                    # If closing_start equals closing_end (zero-length), prefer the immediate
                    # previous path point if it differs (most cases the last drawn vertex).
                    if closing_start == closing_end and idx > 0 and path_points[idx - 1] != closing_end:
                        closing_start = path_points[idx - 1]
                    else:
                        # Otherwise, try to find a nearby last-drawn point by scanning previous
                        # path points. This helps when extracted closing point equals the start
                        # and the immediate previous point is also identical due to sampling.
                        if closing_start == closing_end:
                            last_non_equal = None
                            for j in range(idx - 1, -1, -1):
                                if path_points[j] != closing_end:
                                    last_non_equal = path_points[j]
                                    break
                            if last_non_equal is not None:
                                closing_start = last_non_equal

                    # If still identical, try to find the nearest already-drawn pixel and
                    # connect from there. This helps when sampling produced identical
                    # points but the visible stroke extends nearby.
                    if closing_start == closing_end and len(drawn_points) > 0:
                        try:
                            dp = np.array(list(drawn_points), dtype=np.int32)
                            if dp.size > 0:
                                dists = np.sqrt((dp[:,0] - closing_end[0])**2 + (dp[:,1] - closing_end[1])**2)
                                min_idx = int(np.argmin(dists))
                                if dists[min_idx] <= 50:  # only accept if reasonably close
                                    closing_start = (int(dp[min_idx,0]), int(dp[min_idx,1]))
                        except Exception:
                            pass

                    print(f"    🔒 Dessin de la ligne de fermeture de {closing_start} vers {closing_end}")
                    
                    # Nettoyer et réutiliser le buffer de masque de ligne pour la fermeture
                    line_mask.fill(0)
                    # Use 1px thickness for closing lines to avoid visual prominence
                    cv2.line(line_mask, closing_start, closing_end, 255, thickness=PATH_FOLLOW_DRAW_RADIUS, lineType=cv2.LINE_AA)
                    
                    # Trouver tous les pixels le long de la ligne de fermeture
                    close_pixels_y, close_pixels_x = np.where(line_mask > 0)
                    
                    # Créer des masques pour vérification des limites
                    close_in_bounds = ((close_pixels_x >= 0) & (close_pixels_x < variables.resize_wd) &
                                       (close_pixels_y >= 0) & (close_pixels_y < variables.resize_ht))
                    
                    # Obtenir les coordonnées valides
                    close_valid_y = close_pixels_y[close_in_bounds]
                    close_valid_x = close_pixels_x[close_in_bounds]
                    
                    # Vérifier quels pixels font partie du dessin (vectorisé)
                    close_is_content = variables.img_thresh[close_valid_y, close_valid_x] < PATH_FOLLOW_PIXEL_THRESHOLD

                    # Copier les couleurs directement depuis l'image originale pour une fidélité maximale
                    # Si la ligne de fermeture recoupe du contenu original, copier pixel par pixel;
                    # sinon, tenter de prélever une couleur des pixels déjà dessinés (drawn_frame)
                    # près du point de départ. En dernier recours, utiliser le noir.
                    if np.any(close_is_content):
                        # Copier les couleurs directement depuis l'image originale pour rester fidèle pixel par pixel
                        variables.drawn_frame[close_valid_y, close_valid_x] = variables.img[close_valid_y, close_valid_x]
                    else:
                        # Chercher une couleur dans les pixels déjà dessinés près du point de départ du segment
                        # (closing_start), car c'est là où le tracé commence et a déjà été dessiné
                        cx, cy = int(closing_start[0]), int(closing_start[1])
                        found_color = None
                        radius_search = 15  # Rayon de recherche augmenté pour mieux trouver les pixels dessinés
                        h, w = variables.drawn_frame.shape[:2]
                        for r in range(1, radius_search + 1):
                            x0 = max(0, cx - r)
                            x1 = min(w - 1, cx + r)
                            y0 = max(0, cy - r)
                            y1 = min(h - 1, cy + r)
                            region = variables.drawn_frame[y0:y1+1, x0:x1+1]
                            if region.size == 0:
                                continue
                            # Trouver pixel non-blanc (déjà dessiné)
                            mask_nonwhite = np.any(region < 250, axis=2)
                            if np.any(mask_nonwhite):
                                coords = np.where(mask_nonwhite)
                                ry, rx = coords[0][0], coords[1][0]
                                found_color = region[ry, rx]
                                break
                        if found_color is not None:
                            close_content_color = found_color.astype(np.uint8)
                        else:
                            # Fallback: noir
                            close_content_color = np.array([0, 0, 0], dtype=np.uint8)
                        
                        # Appliquer la couleur sur tous les pixels de la ligne de fermeture (force draw)
                        variables.drawn_frame[close_valid_y, close_valid_x] = close_content_color

                    # Ajouter des cercles aux extrémités pour des coins arrondis (line join)
                    # Rayon du cercle = 1 pixel (même épaisseur que la ligne de fermeture)
                    for endpoint in [closing_start, closing_end]:
                        ep_x, ep_y = int(endpoint[0]), int(endpoint[1])
                        # Créer un petit cercle au point de jonction
                        cap_mask = np.zeros_like(line_mask)
                        cv2.circle(cap_mask, (ep_x, ep_y), 1, 255, -1, cv2.LINE_AA)
                        cap_y, cap_x = np.where(cap_mask > 0)
                        cap_bounds = ((cap_x >= 0) & (cap_x < variables.resize_wd) &
                                     (cap_y >= 0) & (cap_y < variables.resize_ht))
                        cap_valid_y = cap_y[cap_bounds]
                        cap_valid_x = cap_x[cap_bounds]
                        # Copier les couleurs depuis l'image originale pour rester fidèle
                        variables.drawn_frame[cap_valid_y, cap_valid_x] = variables.img[cap_valid_y, cap_valid_x]

                    # Mettre à jour les points dessinés
                    for ly, lx in zip(close_valid_y, close_valid_x):
                        drawn_points.add((lx, ly))
                    
                    # ANIMATION DE LA LIGNE DE FERMETURE
                    # Interpoler des points le long de la ligne de fermeture pour créer l'animation
                    # Calculer la distance de la ligne de fermeture
                    close_distance = np.sqrt((closing_end[0] - closing_start[0])**2 + (closing_end[1] - closing_start[1])**2)
                    
                    # Déterminer le nombre de points d'interpolation basé sur la distance
                    # Utiliser un espacement similaire à celui des points normaux pour une animation cohérente
                    num_close_points = max(2, int(close_distance / 5))  # Un point tous les ~5 pixels
                    
                    # Interpoler les points entre closing_start et closing_end
                    for i in range(num_close_points):
                        t = i / (num_close_points - 1) if num_close_points > 1 else 0
                        interp_x = int(closing_start[0] + t * (closing_end[0] - closing_start[0]))
                        interp_y = int(closing_start[1] + t * (closing_end[1] - closing_start[1]))
                        
                        # Ajouter un tremblement naturel de la main
                        close_jitter_x = (np.random.random() - 0.5) * 2 * jitter_amount
                        close_jitter_y = (np.random.random() - 0.5) * 2 * jitter_amount
                        close_hand_x = int(interp_x + close_jitter_x)
                        close_hand_y = int(interp_y + close_jitter_y)
                        
                        # Limiter aux bords de l'image
                        close_hand_x = max(0, min(close_hand_x, variables.resize_wd - 1))
                        close_hand_y = max(0, min(close_hand_y, variables.resize_ht - 1))
                        
                        # Dessiner la frame avec la main à cette position
                        close_frame_with_hand = draw_hand_on_img(
                            variables.drawn_frame.copy(),
                            variables.hand,
                            close_hand_x,
                            close_hand_y,
                            variables.hand_mask_inv,
                            variables.hand_ht,
                            variables.hand_wd,
                            variables.resize_ht,
                            variables.resize_wd,
                        )
                        
                        # Appliquer le filigrane si spécifié
                        if variables.watermark_path:
                            close_frame_with_hand = apply_watermark(
                                close_frame_with_hand,
                                variables.watermark_path,
                                variables.watermark_position,
                                variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        
                        # Écrire la frame (utiliser un skip_rate réduit pour la fermeture)
                        # On écrit plus de frames pour montrer clairement la fermeture
                        if i % max(1, skip_rate // 4) == 0 or i == num_close_points - 1:
                            variables.video_object.write(close_frame_with_hand)
                            variables.frames_written += 1
                            
                            # Capturer les données d'animation si l'export JSON est activé
                            if variables.export_json:
                                close_frame_data = {
                                    "frame_number": len(variables.animation_data["frames_written"]),
                                    "path_point_index": int(idx),
                                    "is_closing_line": True,
                                    "closing_progress": float(t),
                                    "path_point": {"x": int(interp_x), "y": int(interp_y)},
                                    "hand_position": {
                                        "x": int(close_hand_x),
                                        "y": int(close_hand_y),
                                        "jitter": {"x": float(close_jitter_x), "y": float(close_jitter_y)}
                                    },
                                    "speed_factor": 1.0,
                                    "points_remaining": int(len(path_points) - idx - 1)
                                }
                                variables.animation_data["frames_written"].append(close_frame_data)
                    
                    print(f"    ✅ Animation de fermeture générée avec {num_close_points} points interpolés")
            
            if not reveal_mode:
                # Mode classique : dessiner un cercle supplémentaire au point pen_up
                _draw_circle_at_point(px, py, cap_radius, variables, drawn_points, force_draw=True)
            # Le crayon sera levé - le prochain segment commencera de zéro
            prev_point = None

        # Ajouter un tremblement naturel de la main
        jitter_x = (np.random.random() - 0.5) * 2 * jitter_amount
        jitter_y = (np.random.random() - 0.5) * 2 * jitter_amount
        hand_coord_x = int(px + jitter_x)
        hand_coord_y = int(py + jitter_y)

        # Limiter aux bords de l'image
        hand_coord_x = max(0, min(hand_coord_x, variables.resize_wd - 1))
        hand_coord_y = max(0, min(hand_coord_y, variables.resize_ht - 1))

        # Dessiner la main sur la frame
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

        # Varier la vitesse naturellement mais avec un taux de saut réduit pour un mouvement plus réaliste
        speed_factor = 1.0 + (np.random.random() - 0.5) * 2 * speed_variation
        # Réduire l'effet de skip_rate en divisant par 2 pour une animation plus fluide (plus de frames)
        base_skip_rate = max(1, skip_rate // 2)
        adjusted_skip_rate = max(1, int(base_skip_rate * speed_factor))

        # Écrire la frame selon le taux de saut ajusté
        if counter % adjusted_skip_rate == 0 or idx == len(path_points) - 1:
            # Appliquer le filigrane si spécifié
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

            # Capturer les données d'animation si l'export JSON est activé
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
        
        # Gérer l'animation de levée de main lorsque pen_up est vrai
        # Cela empêche la main de sembler "sauter" vers le segment suivant
        if idx in pen_up_markers and idx < len(path_points) - 1:
            # Ajouter des frames montrant la main se levant et s'éloignant
            # Cela crée une transition naturelle entre les segments déconnectés
            NUM_LIFT_FRAMES = 3  # Nombre de frames pour l'animation de levée
            
            # Animer la main se déplaçant vers le haut et légèrement sur le côté
            for lift_frame in range(NUM_LIFT_FRAMES):
                # Progression de 0 à 1 à travers l'animation de levée
                lift_progress = (lift_frame + 1) / NUM_LIFT_FRAMES
                
                # Déplacer la main vers le haut et légèrement vers la droite (mouvement naturel de levée de main)
                lift_offset_y = -int(30 * lift_progress)  # Déplacer vers le haut de 30 pixels
                lift_offset_x = int(15 * lift_progress)   # Déplacer vers la droite de 15 pixels
                
                lifted_hand_x = max(0, min(hand_coord_x + lift_offset_x, variables.resize_wd - 1))
                lifted_hand_y = max(0, min(hand_coord_y + lift_offset_y, variables.resize_ht - 1))
                
                # Dessiner la frame sans main sur la dernière frame de levée (main complètement levée)
                if lift_frame == NUM_LIFT_FRAMES - 1:
                    # La main est complètement levée - montrer juste le dessin
                    lifted_frame = variables.drawn_frame.copy()
                else:
                    # La main se lève - montrer la main en position levée
                    lifted_frame = draw_hand_on_img(
                        variables.drawn_frame.copy(),
                        variables.hand,
                        lifted_hand_x,
                        lifted_hand_y,
                        variables.hand_mask_inv,
                        variables.hand_ht,
                        variables.hand_wd,
                        variables.resize_ht,
                        variables.resize_wd,
                    )
                
                # Appliquer le filigrane si spécifié
                if variables.watermark_path:
                    lifted_frame = apply_watermark(
                        lifted_frame,
                        variables.watermark_path,
                        variables.watermark_position,
                        variables.watermark_opacity,
                        variables.watermark_scale
                    )
                
                variables.video_object.write(lifted_frame)
                variables.frames_written += 1

        # Indicateur de progression
        if idx > 0 and idx % PATH_FOLLOW_PROGRESS_INTERVAL == 0:
            progress = (idx / len(path_points)) * 100
            print(f"  Suivi de tracé: {progress:.1f}% ({idx}/{len(path_points)} points)")

    # Après avoir dessiné tous les points, finaliser l'image
    if reveal_mode:
        # Mode révélation : afficher l'image SVG originale complète SANS les traits noirs
        # Remplacer la frame complète par l'image originale colorée
        if apply_final_fill:
            # Si c'est un SVG, rasteriser pour obtenir les vraies couleurs
            if svg_path and svg_path.lower().endswith('.svg'):
                print(f"  🎨 Rasterisation SVG pour colorisation finale...")
                try:
                    # Rasteriser le SVG aux dimensions correctes
                    svg_rgba = _rasterize_svg(svg_path, variables.resize_wd, variables.resize_ht)
                    
                    # Debug: Check if SVG is valid
                    if svg_rgba is None or svg_rgba.size == 0:
                        print(f"  ⚠️ Rasterized SVG is empty")
                        variables.drawn_frame[:, :, :] = variables.img
                    else:
                        # Check alpha channel
                        if svg_rgba.shape[2] == 4:
                            alpha_mean = np.mean(svg_rgba[:, :, 3])
                            print(f"  🔍 SVG rasterized: shape={svg_rgba.shape}, mean_alpha={alpha_mean:.2f}")
                            
                            if alpha_mean < 1.0: # Very low opacity
                                print(f"  ⚠️ Rasterized SVG is mostly transparent. Checking content...")
                                # Check if there is ANY content
                                max_alpha = np.max(svg_rgba[:, :, 3])
                                if max_alpha == 0:
                                    print(f"  ❌ SVG is fully transparent! Using original image instead.")
                                    variables.drawn_frame[:, :, :] = variables.img
                                    # Skip composition
                                    svg_rgba = None
                        
                        if svg_rgba is not None:
                            # Convert RGBA -> BGR for compatibility
                            # Use drawn_frame (stroke) as background so we don't lose the stroke 
                            # if the SVG has transparency (unless it's fully opaque)
                            svg_bgr = _composite_rgba(
                                variables.drawn_frame.copy(),
                                svg_rgba,
                                variables.resize_wd // 2,
                                variables.resize_ht // 2
                            )
                            variables.drawn_frame[:, :, :] = svg_bgr
                            print(f"  ✅ SVG rasterisé et couplé appliqué")
                except Exception as e:
                    print(f"  ⚠️ Erreur de rasterisation SVG: {e}, utilisation de l'image originale")
                    variables.drawn_frame[:, :, :] = variables.img
            else:
                # Pour les images non-SVG, utiliser l'image originale
                variables.drawn_frame[:, :, :] = variables.img
    else:
        # Mode classique : appliquer le remplissage final selon la configuration
        if apply_final_fill:
            # Créer un masque à partir des points dessinés avec une certaine dilatation pour assurer une couverture complète
            drawn_mask = np.zeros((variables.resize_ht, variables.resize_wd), dtype=np.uint8)
            for lx, ly in drawn_points:
                if 0 <= ly < variables.resize_ht and 0 <= lx < variables.resize_wd:
                    drawn_mask[ly, lx] = 255
            # Dilater le masque pour couvrir toute la largeur des traits dessinés et les pixels proches
            # Cela garantit que toute la zone dessinée est colorée, pas seulement la ligne centrale
            kernel_size = PATH_FOLLOW_DRAW_RADIUS * 2 + PATH_FOLLOW_MASK_DILATION_BUFFER
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
            drawn_mask_dilated = cv2.dilate(drawn_mask, kernel, iterations=1)
            
            # Appliquer une fermeture morphologique UNIQUEMENT s'il n'y a PAS de marqueurs pen_up
            # La fermeture morphologique élimine les petits gaps dans un tracé continu
            # MAIS elle connecterait aussi les segments intentionnellement séparés par pen_up
            if len(pen_up_markers) == 0:
                # Pas de pen_up: appliquer la fermeture pour éliminer les petits gaps
                close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
                final_drawn_mask = cv2.morphologyEx(drawn_mask_dilated, cv2.MORPH_CLOSE, close_kernel)
            else:
                # Pen_up présents: utiliser le masque dilaté directement pour préserver les gaps intentionnels
                final_drawn_mask = drawn_mask_dilated

            # Si une couleur spécifique est fournie, l'utiliser
            if final_fill_color is not None:
                # Remplir avec la couleur spécifiée
                final_mask = final_drawn_mask > 0
                variables.drawn_frame[final_mask] = final_fill_color
            else:
                # Sinon, utiliser l'image originale (comportement par défaut)
                # Créer un masque de contenu: pixels non-blancs dans l'image originale
                content_mask = get_content_mask(variables.img, 255)  # CACHING: Use cached mask computation
                # Copier uniquement les pixels qui sont À LA FOIS dans la zone dessinée ET qui ont du contenu
                final_mask = (final_drawn_mask > 0) & content_mask
                variables.drawn_frame[final_mask] = variables.img[final_mask]
    
    # Écrire plusieurs frames finales SANS la main pour montrer le dessin terminé
    # Cela assure que la main disparaît et que le résultat complet est visible pendant un temps suffisant
    # Écrire 10 frames donne environ 0.33 secondes à 30fps ou 0.2 secondes à 50fps
    final_frame_without_hand = variables.drawn_frame.copy()

    # Appliquer le filigrane si spécifié
    if variables.watermark_path:
        final_frame_without_hand = apply_watermark(
            final_frame_without_hand,
            variables.watermark_path,
            variables.watermark_position,
            variables.watermark_opacity,
            variables.watermark_scale
        )
    # Écrire plusieurs frames finales pour garantir que la complétion est visible
    NUM_FINAL_FRAMES = 10  # Maintenir le résultat final pendant ~0.33s à 30fps
    for _ in range(NUM_FINAL_FRAMES):
        variables.video_object.write(final_frame_without_hand)
        variables.frames_written += 1
    print(f"  ✅ Suivi de tracé complet: {len(path_points)} points tracés, {NUM_FINAL_FRAMES} frames finales écrites")

def draw_path_follow_then_color(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10,
    jitter_amount=PATH_FOLLOW_DEFAULT_JITTER, 
    speed_variation=PATH_FOLLOW_DEFAULT_SPEED_VARIATION, 
    point_sampling=PATH_FOLLOW_DEFAULT_SAMPLING,
    coloriage_pattern='diagonal',
    path_config=None,
    svg_path=None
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
    
    # Save the original img before path_follow for later masking
    img_original = variables.img.copy()
    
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
        path_config=path_config,
        svg_path=svg_path
    )
    
    print(f"  ✅ Phase 1 complete: Outlines drawn")
    
    # CRITICAL FIX: Update variables.img to only contain pixels that were actually drawn
    # This prevents coloriage from coloring areas that should remain white due to pen_up
    # The path_follow function has already masked drawn_frame, now we need to mask img too
    # Create a mask from drawn_frame: any non-white pixel was actually drawn
    actually_drawn_mask = np.any(variables.drawn_frame < 255, axis=2)
    
    # Create a new img that only has content in the drawn areas
    # Start with white background and copy only the pixels from original img where content was drawn
    img_masked = np.full_like(img_original, 255, dtype=np.uint8)
    img_masked[actually_drawn_mask] = img_original[actually_drawn_mask]
    
    # Update variables.img to the masked version
    variables.img = img_masked
    
    # Regenerate img_thresh from the masked img
    # This ensures coloriage only sees pixels that were actually drawn
    variables.img_thresh = cv2.cvtColor(variables.img, cv2.COLOR_BGR2GRAY)
    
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


def _process_tile_batch(tile_indices, grid_of_cuts, img_gray_bgr, split_len, black_pixel_threshold, mode):
    """
    Process a batch of tiles in parallel.
    Returns list of tile result dictionaries.
    
    This function is designed to be called by worker threads.
    """
    results = []
    for tile_idx in tile_indices:
        i, j = tile_idx
        tile_to_draw = grid_of_cuts[i][j]
        tile_ht, tile_wd = tile_to_draw.shape
        
        # Calculate tile coordinates
        range_v_start = i * split_len
        range_v_end = range_v_start + tile_ht
        range_h_start = j * split_len
        range_h_end = range_h_start + tile_wd
        
        # Get gray tile
        gray_tile_bgr = img_gray_bgr[range_v_start:range_v_end, range_h_start:range_h_end]
        
        # Prepare tile data
        if mode == 'eraser':
            tile_data = np.full((tile_ht, tile_wd, 3), 255, dtype=np.uint8)
        else:
            content_mask = tile_to_draw < black_pixel_threshold
            tile_data = gray_tile_bgr.copy()
            tile_data[~content_mask] = 0  # Mark non-content as 0 for masking
        
        # Hand coordinates (center of tile)
        hand_coord_x = range_h_start + int(tile_wd / 2)
        hand_coord_y = range_v_start + int(tile_ht / 2)
        
        results.append({
            'tile_idx': (i, j),
            'tile_data': tile_data,
            'coords': (range_v_start, range_v_end, range_h_start, range_h_end),
            'hand_pos': (hand_coord_x, hand_coord_y),
            'content_mask': content_mask if mode != 'eraser' else None
        })
    
    return results


def draw_kivg_animation(variables, svg_path, kivg_config=None):
    """
    Draw SVG animation using kivg integration.
    
    This function uses the kivg plugin to generate SVG line animation frames
    and writes them to the video writer. The hand is added using griboo-engine's
    existing draw_hand_on_img function for consistent positioning.
    
    Args:
        variables: AllVariables object containing frame data and settings
        svg_path: Path to the SVG file
        kivg_config: Optional dict with kivg-specific configuration:
            - fill: Whether to fill shapes after drawing (default: True)
            - animate: Whether to animate (default: True)
            - anim_type: 'seq' or 'par' (default: 'seq')
            - line_width: Width of lines (default: 2)
            - line_color: RGBA color for lines (default: black)
            - fps: Frames per second (default: from variables)
            - duration: Total animation duration in seconds
            - hand_draw: Whether to show hand during drawing (default: True)
            - background: Background color (default: white)
            
    Returns:
        True if successful, False otherwise
    """
    if not KIVG_INTEGRATION_AVAILABLE:
        print("  ⚠️ Kivg integration not available")
        return False
    
    if not svg_path:
        print("  ⚠️ No SVG path provided for kivg_draw mode")
        return False
    
    # Resolve SVG path
    if not os.path.isabs(svg_path):
        svg_path = os.path.join(base_path, svg_path)
    
    if not os.path.exists(svg_path):
        print(f"  ⚠️ SVG file not found: {svg_path}")
        return False
    
    # Default configuration
    config = kivg_config or {}
    
    # Parse configuration
    fill = config.get('fill', True)
    animate = config.get('animate', True)
    anim_type = config.get('anim_type', 'seq')
    line_width = config.get('line_width', config.get('stroke_width', 2))
    
    # Parse line color
    line_color = config.get('line_color', config.get('stroke_color', (0, 0, 0, 255)))
    if isinstance(line_color, (list, tuple)):
        if len(line_color) == 3:
            line_color = tuple(line_color) + (255,)
        else:
            line_color = tuple(line_color)
    else:
        line_color = parse_color_to_rgba(line_color)
    
    fps = config.get('fps', variables.frame_rate)
    duration = config.get('duration', None)
    
    # Whether to show hand during drawing (using griboo-engine's method)
    hand_draw = config.get('hand_draw', True)  # Default to True for consistency
    
    # Parse background color
    background_color = config.get('background', '#ffffff')
    if isinstance(background_color, str):
        background = parse_color_to_rgba(background_color)
    elif isinstance(background_color, (list, tuple)):
        if len(background_color) == 3:
            background = tuple(background_color) + (255,)
        else:
            background = tuple(background_color)
    else:
        background = (255, 255, 255, 255)
    
    print(f"  🎨 Generating kivg animation from: {os.path.basename(svg_path)}")
    print(f"      Resolution: {variables.resize_wd}x{variables.resize_ht}")
    print(f"      Animation type: {anim_type}")
    print(f"      Fill: {fill}, Line width: {line_width}")
    print(f"      Hand draw: {hand_draw} (using griboo-engine method)")
    
    # Import the function that generates frames with positions
    from kivg_integration import generate_kivg_frames_with_positions
    
    # Generate animation frames WITHOUT hand (we'll add it with griboo-engine's method)
    frames, positions = generate_kivg_frames_with_positions(
        svg_path=svg_path,
        width=variables.resize_wd,
        height=variables.resize_ht,
        background=background,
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
    
    # Check if hand is available for drawing
    has_hand = (hand_draw and 
                hasattr(variables, 'hand') and variables.hand is not None and
                hasattr(variables, 'hand_mask_inv') and variables.hand_mask_inv is not None)
    
    if hand_draw and not has_hand:
        print("  ⚠️ Hand images not available, drawing without hand")
    
    # Write frames to video writer, adding hand overlay if configured
    for idx, frame in enumerate(frames):
        frame_to_write = frame.copy()
        
        # Add hand overlay using griboo-engine's method if hand_draw is enabled
        if has_hand and idx < len(positions):
            hand_coord_x, hand_coord_y = positions[idx]
            
            # Use griboo-engine's draw_hand_on_img function for consistent positioning
            frame_to_write = draw_hand_on_img(
                frame_to_write,
                variables.hand,
                hand_coord_x,
                hand_coord_y,
                variables.hand_mask_inv,
                variables.hand_ht,
                variables.hand_wd,
                variables.resize_ht,
                variables.resize_wd
            )
        
        # Write frame to video
        if hasattr(variables, 'video_writer') and variables.video_writer is not None:
            variables.video_writer.write(frame_to_write)
            variables.frames_written = getattr(variables, 'frames_written', 0) + 1
        elif hasattr(variables, 'video_object') and variables.video_object is not None:
            variables.video_object.write(frame_to_write)
            variables.frames_written = getattr(variables, 'frames_written', 0) + 1
        
        # Update drawn_frame for compatibility with other parts of the engine
        if hasattr(variables, 'drawn_frame'):
            variables.drawn_frame = frame_to_write.copy()
    
    # Store animation data for export if needed
    if variables.export_json:
        variables.animation_data = {
            "type": "kivg_draw",
            "svg_path": svg_path,
            "frames_generated": len(frames),
            "anim_type": anim_type,
            "fill": fill,
            "hand_positions": [{"x": p[0], "y": p[1]} for p in positions]
        }
    
    return True


def draw_masked_object(
    variables, object_mask=None, skip_rate=5, black_pixel_threshold=10, mode='draw', 
    eraser=None, eraser_mask_inv=None, eraser_ht=0, eraser_wd=0, path_config=None, coloriage_pattern='diagonal',
    reveal_mode=False, reveal_radius=PATH_FOLLOW_DEFAULT_REVEAL_RADIUS,
    final_fill_color=None, apply_final_fill=True, stroke_color=(0, 0, 0), svg_path=None,
    kivg_config=None
):
    """
    Implémente la logique de dessin en quadrillage.
    Sépare l'image en blocs, sélectionne le bloc le plus proche à dessiner
    et enregistre la trame.
    
    Args:
        mode: Animation mode
            - 'draw': normal drawing with hand
            - 'eraser': zigzag eraser with hand (improved in v2.0)
            - 'eraser_zigzag': explicit zigzag eraser with hand
            - 'flood_fill': region-based filling
            - 'coloriage': progressive coloring with patterns
            - 'path_follow': point-by-point path animation
            - 'path_follow_then_color': autonomous path follow with auto-coloring
            - 'kivg_draw': SVG line animation using kivg plugin
            - 'static': no animation
        eraser: Eraser image (deprecated, not used in zigzag mode)
        eraser_mask_inv: Inverted eraser mask (deprecated, not used in zigzag mode)
        eraser_ht, eraser_wd: Eraser dimensions (deprecated, not used in zigzag mode)
        path_config: Optional dict with predefined path points for path_follow mode
        coloriage_pattern: Pattern for coloriage mode ('diagonal', 'horizontal', or 'vertical')
        kivg_config: Optional dict with kivg-specific configuration for kivg_draw mode
    """
    # print("Skip Rate: ", skip_rate)
    
    # For flood_fill mode, use the dedicated flood fill function
    if mode == 'flood_fill':
        draw_flood_fill(variables, object_mask, skip_rate, black_pixel_threshold)
        return
    
    # For coloriage mode, use the dedicated coloriage function
    if mode == 'coloriage':
        draw_coloriage(variables, object_mask, skip_rate, black_pixel_threshold, coloriage_pattern)
        return
    
    # For kivg_draw mode, use the kivg integration for SVG line animation
    if mode == 'kivg_draw':
        if not KIVG_INTEGRATION_AVAILABLE:
            print("  ⚠️ Kivg integration not available, falling back to path_follow")
            mode = 'path_follow'
        else:
            print("  🎨 Mode kivg_draw: utilisation de kivg pour l'animation SVG...")
            success = draw_kivg_animation(variables, svg_path, kivg_config)
            if success:
                return
            else:
                print("  ⚠️ Kivg animation failed, falling back to path_follow")
                mode = 'path_follow'
    
    # For path_follow mode, use the dedicated path follow function
    if mode == 'path_follow':
        draw_path_follow(variables, object_mask, skip_rate, black_pixel_threshold,
                        eraser, eraser_mask_inv, eraser_ht, eraser_wd,
                        path_config=path_config,
                        reveal_mode=reveal_mode,
                        reveal_radius=reveal_radius,
                        final_fill_color=final_fill_color,
                        apply_final_fill=apply_final_fill,
                        stroke_color=stroke_color,
                        svg_path=svg_path)
        return
    
    # For path_follow_then_color mode, use the autonomous path follow with auto-coloring
    if mode == 'path_follow_then_color':
        draw_path_follow_then_color(
            variables=variables,
            object_mask=object_mask,
            skip_rate=skip_rate,
            black_pixel_threshold=black_pixel_threshold,
            coloriage_pattern=coloriage_pattern,
            path_config=path_config,
            svg_path=svg_path
        )
        return
    
    # For eraser mode with zigzag, use the dedicated zigzag eraser function
    # BEHAVIORAL CHANGE (v2.0): 'eraser' mode now uses zigzag pattern with hand image
    # for more natural and realistic erasing animation (consistent with coloriage improvements)
    # Old tile-based behavior removed as zigzag provides better visual quality
    if mode == 'eraser_zigzag' or mode == 'eraser':
        # Use zigzag eraser (with hand, not eraser image)
        draw_eraser_zigzag(variables, object_mask, skip_rate, black_pixel_threshold)
        return
        if object_mask is not None:
            object_ind = np.where(object_mask == 255)
            variables.drawn_frame[object_ind] = variables.img[object_ind]
        else:
            variables.drawn_frame[:, :, :] = variables.img
    
    # Si un masque d'objet est fourni, le seuil s'appliquera uniquement à cette zone
    img_thresh_copy = variables.img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_thresh_copy[object_mask_black_ind] = 255

    selected_ind_val = None
    selected_ind = 0
    
    # Initialize animation data if JSON export is enabled
    if variables.export_json:
        variables.animation_data = {
            "drawing_sequence": [],
            "frames_written": []
        }
    
    # Calculer le nombre de coupes pour la grille
    n_cuts_vertical = int(math.ceil(variables.resize_ht / variables.split_len))
    n_cuts_horizontal = int(math.ceil(variables.resize_wd / variables.split_len))

    # Construire la grille de tuiles (même les tuiles de bord de taille inégale)
    grid_of_cuts = []
    for i in range(n_cuts_vertical):
        row_cuts = []
        for j in range(n_cuts_horizontal):
            y_start = i * variables.split_len
            y_end = min(y_start + variables.split_len, variables.resize_ht)
            x_start = j * variables.split_len
            x_end = min(x_start + variables.split_len, variables.resize_wd)
            tile = img_thresh_copy[y_start:y_end, x_start:x_end]
            row_cuts.append(tile)
        grid_of_cuts.append(row_cuts)
    
    # Note: grid_of_cuts is kept as nested lists (not converted to numpy array)
    # because tiles can have inconsistent sizes at image borders

    # OPTIMIZATION: Vectorized tile detection (much faster than loop)
    # Pre-compute which tiles have content
    tile_has_content = np.zeros((n_cuts_vertical, n_cuts_horizontal), dtype=bool)
    for i in range(n_cuts_vertical):
        for j in range(n_cuts_horizontal):
            # Vectorized check (faster than np.sum)
            tile_has_content[i, j] = np.any(grid_of_cuts[i][j] < black_pixel_threshold)
    
    # Get indices of tiles with content (vectorized)
    cut_black_indices = np.argwhere(tile_has_content)
    
    # IMPROVEMENT: Sort tiles in diagonal pattern for more natural drawing
    # Similar to coloriage, organize tiles by diagonal bands (i+j) for zigzag effect
    # This creates a more organic, hand-drawn feel compared to horizontal scanning
    if len(cut_black_indices) > 0:
        # Calculate diagonal index for each tile (row + column)
        diagonal_indices = cut_black_indices[:, 0] + cut_black_indices[:, 1]
        
        # Sort by diagonal, then alternate direction within each diagonal
        # Group tiles by diagonal
        unique_diagonals = np.unique(diagonal_indices)
        sorted_indices = []
        
        for diag_idx, diag_val in enumerate(unique_diagonals):
            # Get all tiles in this diagonal
            tiles_in_diagonal = cut_black_indices[diagonal_indices == diag_val]
            
            # Zigzag: alternate sort direction for natural appearance
            if diag_idx % 2 == 0:
                # Even diagonals: sort by row (top to bottom)
                tiles_in_diagonal = tiles_in_diagonal[tiles_in_diagonal[:, 0].argsort()]
            else:
                # Odd diagonals: sort by row descending (bottom to top)
                tiles_in_diagonal = tiles_in_diagonal[tiles_in_diagonal[:, 0].argsort()[::-1]]
            
            sorted_indices.append(tiles_in_diagonal)
        
        # Concatenate all sorted tiles
        cut_black_indices = np.vstack(sorted_indices)

    counter = 0
    
    # OPTIMIZATION: Process tiles in batches for better performance
    # Increased batch size significantly reduces frame count while maintaining realistic appearance
    TILES_PER_BATCH = 10  # Process multiple tiles before writing frame (doubled for faster rendering)
    tiles_in_current_batch = 0
    
    # OPTIMIZATION: Pre-convert grayscale image to BGR once (avoid repeated conversion)
    img_gray_bgr = cv2.cvtColor(variables.img_gray, cv2.COLOR_GRAY2BGR)
    
    # MULTI-THREADING: Determine optimal number of workers
    # Use CPU count but cap at 4 to avoid overhead
    num_workers = min(4, multiprocessing.cpu_count())
    
    print(f"  🚀 Multi-threading enabled: {num_workers} workers for tile processing")
    
    # Continue tant qu'il y a des tuiles à dessiner
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        while len(cut_black_indices) > 0:
            # Determine batch size for parallel processing
            batch_size = min(TILES_PER_BATCH, len(cut_black_indices))
            
            # Get next batch of tile indices
            batch_tile_indices = [tuple(idx) for idx in cut_black_indices[:batch_size]]
            
            # Process batch in parallel
            future = executor.submit(
                _process_tile_batch,
                batch_tile_indices,
                grid_of_cuts,
                img_gray_bgr,
                variables.split_len,
                black_pixel_threshold,
                mode
            )
            
            # Get results (this blocks until batch is complete)
            batch_results = future.result()
            
            # Apply results to drawn_frame sequentially (thread-safe)
            for result in batch_results:
                v_start, v_end, h_start, h_end = result['coords']
                
                if mode == 'eraser':
                    variables.drawn_frame[v_start:v_end, h_start:h_end] = result['tile_data']
                else:
                    content_mask = result['content_mask']
                    variables.drawn_frame[v_start:v_end, h_start:h_end][content_mask] = result['tile_data'][content_mask]
                
                # Track last hand position for this batch
                hand_coord_x, hand_coord_y = result['hand_pos']
            
            # Remove processed tiles from queue
            cut_black_indices = cut_black_indices[batch_size:]
            
            counter += batch_size
            tiles_in_current_batch += batch_size
            
            # OPTIMIZATION: Write frames less frequently (batch multiple tiles)
            should_write_frame = (tiles_in_current_batch >= TILES_PER_BATCH) or (len(cut_black_indices) == 0) or (counter % skip_rate == 0)
            
            if should_write_frame:
                # Reset batch counter
                tiles_in_current_batch = 0
                
                # OPTIMIZATION: Only draw hand when writing frame (not for every tile)
                # OPTIMIZATION: No .copy() on hand/eraser/masks - they're never modified
                if mode == 'static':
                    drawn_frame_with_hand = variables.drawn_frame.copy()
                elif mode == 'eraser' and eraser is not None:
                    drawn_frame_with_hand = draw_eraser_on_img(
                        variables.drawn_frame.copy(),
                        eraser,  # No copy needed
                        hand_coord_x,
                        hand_coord_y,
                        eraser_mask_inv,  # No copy needed
                        eraser_ht,
                        eraser_wd,
                        variables.resize_ht,
                        variables.resize_wd,
                    )
                else:
                    drawn_frame_with_hand = draw_hand_on_img(
                        variables.drawn_frame.copy(),
                        variables.hand,  # No copy needed
                        hand_coord_x,
                        hand_coord_y,
                        variables.hand_mask_inv,  # No copy needed
                        variables.hand_ht,
                        variables.hand_wd,
                        variables.resize_ht,
                        variables.resize_wd,
                    )
                
                # Apply watermark if specified
                if variables.watermark_path:
                    drawn_frame_with_hand = apply_watermark(
                        drawn_frame_with_hand,
                        variables.watermark_path,
                        variables.watermark_position,
                        variables.watermark_opacity,
                        variables.watermark_scale
                    )
                
                # CACHING: Use smart write to skip duplicate frames
                write_frame_smart(variables, drawn_frame_with_hand)
                
                # Capture animation data if JSON export is enabled
                if variables.export_json:
                    frame_data = {
                        "frame_number": len(variables.animation_data["frames_written"]),
                        "tiles_drawn": batch_size,
                        "hand_position": {
                            "x": int(hand_coord_x),
                            "y": int(hand_coord_y)
                        },
                        "tiles_remaining": int(len(cut_black_indices))
                    }
                    variables.animation_data["frames_written"].append(frame_data)

        if counter % 40 == 0 and len(cut_black_indices) > 0:
            print(f"Tuiles restantes: {len(cut_black_indices)}")

    # Après avoir dessiné toutes les lignes, superposer l'objet original en couleur
    # (sauf en mode eraser où on veut garder l'état effacé)
    # Only overlay where the current layer has content to preserve previously drawn layers
    if mode != 'eraser':
        if object_mask is not None:
            object_ind = np.where(object_mask == 255)
            variables.drawn_frame[object_ind] = variables.img[object_ind]
        else:
            # Create a mask for pixels that belong to the current layer (non-white pixels)
            content_mask = get_content_mask(variables.img, 250)  # CACHING: Use cached mask computation
            # Apply the colored image only where there is content
            variables.drawn_frame[content_mask] = variables.img[content_mask]


def create_fast_video_writer(output_path, width, height, fps, resize_factor=1.0):
    """Creates a video writer optimized for speed using FFmpeg if available."""
    # Calculate target dimensions
    target_width = int(width * resize_factor)
    target_height = int(height * resize_factor)
    
    # Ensure dimensions are even (required for some codecs)
    if target_width % 2 != 0: target_width -= 1
    if target_height % 2 != 0: target_height -= 1
    
    try:
        # Try to use FFmpeg directly for ultrafast encoding
        command = [
            'ffmpeg',
            '-y', # Overwrite output file
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{target_width}x{target_height}',
            '-pix_fmt', 'bgr24',
            '-r', str(fps),
            '-i', '-', # Input from pipe
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '28',
            '-pix_fmt', 'yuv420p',
            output_path
        ]
        
        # Check if ffmpeg is available
        subprocess.check_call(['ffmpeg', '-version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        class FFmpegWriter:
            def __init__(self, process, resize_factor, target_size):
                self.process = process
                self.resize_factor = resize_factor
                self.target_size = target_size
                
            def write(self, frame):
                try:
                    if self.resize_factor != 1.0:
                        frame = cv2.resize(frame, self.target_size, interpolation=cv2.INTER_NEAREST)
                    self.process.stdin.write(frame.tobytes())
                except BrokenPipeError:
                    pass
                    
            def release(self):
                if self.process.stdin:
                    self.process.stdin.close()
                self.process.wait()
                
        print(f"  🚀 Using FFmpeg ultrafast encoder (Resolution: {target_width}x{target_height})")
        return FFmpegWriter(process, resize_factor, (target_width, target_height))
        
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"  ⚠️ FFmpeg not found, falling back to OpenCV VideoWriter")
        # Fallback to OpenCV
        if platform == "android":
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        else:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            
        return cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))


def draw_whiteboard_animations(
    img, mask_path, hand_path, hand_mask_path, save_video_path, variables,
    mode='draw', coloriage_pattern='diagonal'
):
    """Fonction principale pour orchestrer l'animation de dessin.
    
    Args:
        img: Image to animate
        mask_path: Path to mask (optional)
        hand_path: Path to hand image
        hand_mask_path: Path to hand mask
        save_video_path: Output video path
        variables: AllVariables object
        mode: Animation mode ('draw', 'coloriage', 'path_follow', etc.)
        coloriage_pattern: Pattern for coloriage mode ('diagonal', 'horizontal', 'vertical')
    """
    object_mask_exists = (mask_path is not None)

    # 1. Pré-traitement de l'image source et de la main
    variables = preprocess_image(img=img, variables=variables)
    variables = preprocess_hand_image(
        hand_path=hand_path, hand_mask_path=hand_mask_path, variables=variables
    )

    # Preload an optional push-specific hand if provided in data/images
    if 'push_hand_path' in globals() and push_hand_path and 'push_hand_mask_path' in globals() and push_hand_mask_path:
        try:
            p_hand, p_hand_mask, p_hand_mask_inv, p_hand_ht, p_hand_wd = load_hand_from_paths(push_hand_path, push_hand_mask_path)
            if p_hand is not None:
                variables.push_hand = p_hand
                variables.push_hand_mask = p_hand_mask
                variables.push_hand_mask_inv = p_hand_mask_inv
                variables.push_hand_ht = p_hand_ht
                variables.push_hand_wd = p_hand_wd
        except Exception:
            # Ignore push hand loading errors and continue with default hand
            variables.push_hand = None
            variables.push_hand_mask = None
            variables.push_hand_mask_inv = None
            variables.push_hand_ht = 0
            variables.push_hand_wd = 0

    start_time = time.time()

    # 2. Définition de l'objet vidéo
    if variables.fast_mode:
        variables.video_object = create_fast_video_writer(
            save_video_path,
            variables.resize_wd,
            variables.resize_ht,
            variables.frame_rate,
            resize_factor=0.5
        )
    else:
        if platform == "android":
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        else:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v") 
            
        variables.video_object = cv2.VideoWriter(
            save_video_path,
            fourcc,
            variables.frame_rate,
            (variables.resize_wd, variables.resize_ht),
        )

    # 3. Création d'un cadre vide (fond blanc)
    variables.drawn_frame = np.zeros(variables.img.shape, np.uint8) + np.array(
        [255, 255, 255], np.uint8
    )

    # 4. Dessin de l'animation
    # Dessiner l'image entière sans masque
    draw_masked_object(
        variables=variables,
        skip_rate=variables.object_skip_rate,
        mode=mode,
        coloriage_pattern=coloriage_pattern
    )


    # 5. Fin de la vidéo avec l'image originale en couleur
    # Calculate total frames needed for the specified duration
    total_frames_needed = int(variables.frame_rate * variables.end_gray_img_duration_in_sec)
    animation_frames = variables.frames_written
    remaining_frames = max(0, total_frames_needed - animation_frames)
    
    # Display timing information
    animation_duration = animation_frames / variables.frame_rate
    final_hold_duration = remaining_frames / variables.frame_rate
    total_duration = (animation_frames + remaining_frames) / variables.frame_rate
    
    print(f"  ⏱️ Animation: {animation_duration:.2f}s ({animation_frames} frames)")
    print(f"  ⏱️ Final hold: {final_hold_duration:.2f}s ({remaining_frames} frames)")
    print(f"  ⏱️ Total duration: {total_duration:.2f}s")
    
    if animation_frames > total_frames_needed:
        print(f"  ⚠️ Warning: Animation duration ({animation_duration:.2f}s) exceeds specified duration ({variables.end_gray_img_duration_in_sec}s)")
    
    for i in range(remaining_frames):
        # Use drawn_frame for final hold frames to show the completed drawing
        # (not the original image). This ensures the final result matches what was drawn.
        final_frame = variables.drawn_frame.copy()
        # Apply watermark if specified
        if variables.watermark_path:
            final_frame = apply_watermark(
                final_frame,
                variables.watermark_path,
                variables.watermark_position,
                variables.watermark_opacity,
                variables.watermark_scale
            )
        variables.video_object.write(final_frame)
        variables.frames_written += 1

    end_time = time.time()
    print(f"Temps total d'exécution pour le dessin: {end_time - start_time:.2f} secondes")

    # 6. Fermeture de l'objet vidéo
    variables.video_object.release()


def draw_layered_whiteboard_animations(
    layers_config, hand_path, hand_mask_path, save_video_path, variables, base_path=".", slide_config=None
):
    """Dessine une animation avec plusieurs couches, chacune avec son propre skip_rate.
    
    Args:
        layers_config: Liste de configurations de couches
        hand_path: Chemin vers l'image de la main
        hand_mask_path: Chemin vers le masque de la main
        save_video_path: Chemin de sauvegarde de la vidéo
        variables: Objet AllVariables contenant les paramètres
        base_path: Chemin de base pour résoudre les chemins relatifs
        slide_config: Configuration complète de la slide (pour les cameras, etc.)
    """
    # Trier les couches par z_index
    sorted_layers = sorted(layers_config, key=lambda x: x.get('z_index', 0))
    
    # Pré-traiter l'image de la main
    hand = cv2.imread(hand_path)
    hand_mask = cv2.imread(hand_mask_path, cv2.IMREAD_GRAYSCALE)
    top_left, bottom_right = get_extreme_coordinates(hand_mask)
    hand = hand[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    hand_mask = hand_mask[top_left[1] : bottom_right[1], top_left[0] : bottom_right[0]]
    hand_mask_inv = 255 - hand_mask
    hand_mask = hand_mask / 255.0
    hand_mask_inv = hand_mask_inv / 255.0
    
    # Premultiply hand by mask to soften edges and remove background
    hand_mask_3ch = np.stack([hand_mask] * 3, axis=2)
    hand = (hand * hand_mask_3ch).astype(np.uint8)
    
    hand_ht, hand_wd = hand.shape[0], hand.shape[1]
    
    variables.hand_ht = hand_ht
    variables.hand_wd = hand_wd
    variables.hand = hand
    variables.hand_mask = hand_mask
    variables.hand_mask_inv = hand_mask_inv
    
    # Pré-traiter l'image de l'eraser
    eraser_path = os.path.join(os.path.dirname(hand_path), 'eraser.png')
    eraser_mask_path = os.path.join(os.path.dirname(hand_path), 'eraser-mask.png')
    eraser, eraser_mask, eraser_mask_inv, _, eraser_ht, eraser_wd = preprocess_eraser_image(
        eraser_path, eraser_mask_path
    )

    # Pré-charger une main spécifique au push si disponible (push_hand_path défini globalement)
    if 'push_hand_path' in globals() and push_hand_path and 'push_hand_mask_path' in globals() and push_hand_mask_path:
        try:
            p_hand, p_hand_mask, p_hand_mask_inv, p_hand_ht, p_hand_wd = load_hand_from_paths(push_hand_path, push_hand_mask_path)
            if p_hand is not None:
                variables.push_hand = p_hand
                variables.push_hand_mask = p_hand_mask
                variables.push_hand_mask_inv = p_hand_mask_inv
                variables.push_hand_ht = p_hand_ht
                variables.push_hand_wd = p_hand_wd
            else:
                variables.push_hand = None
                variables.push_hand_mask = None
                variables.push_hand_mask_inv = None
                variables.push_hand_ht = 0
                variables.push_hand_wd = 0
        except Exception:
            variables.push_hand = None
            variables.push_hand_mask = None
            variables.push_hand_mask_inv = None
            variables.push_hand_ht = 0
            variables.push_hand_wd = 0

    # Pre-load pointing hand if available
    pointing_hand_path = 'data/images/hand-point.jpg'
    pointing_hand_mask_path = 'data/images/hand-point-mask.png'
    
    # Check if files exist
    if not os.path.exists(pointing_hand_path):
        pointing_hand_path = 'data/images/hand-point.png'
        
    if os.path.exists(pointing_hand_path) and os.path.exists(pointing_hand_mask_path):
        try:
            pt_hand, pt_hand_mask, pt_hand_mask_inv, pt_hand_ht, pt_hand_wd = load_hand_from_paths(pointing_hand_path, pointing_hand_mask_path)
            if pt_hand is not None:
                variables.pointing_hand = pt_hand
                variables.pointing_hand_mask = pt_hand_mask
                variables.pointing_hand_mask_inv = pt_hand_mask_inv
                variables.pointing_hand_ht = pt_hand_ht
                variables.pointing_hand_wd = pt_hand_wd
                print("  ✅ Pointing hand loaded successfully")
            else:
                variables.pointing_hand = None
        except Exception as e:
            print(f"  ⚠️ Failed to load pointing hand: {e}")
            variables.pointing_hand = None
    else:
        variables.pointing_hand = None

    
    start_time = time.time()
    
    # Créer l'objet vidéo
    if variables.fast_mode:
        variables.video_object = create_fast_video_writer(
            save_video_path,
            variables.resize_wd,
            variables.resize_ht,
            variables.frame_rate,
            resize_factor=0.5
        )
    else:
        if platform == "android":
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        else:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        
        variables.video_object = cv2.VideoWriter(
            save_video_path,
            fourcc,
            variables.frame_rate,
            (variables.resize_wd, variables.resize_ht),
        )
    
    # Créer un canvas avec la couleur de fond spécifiée
    # Parse background color from slide_config
    background_color_bgr = (255, 255, 255)  # Default white
    if slide_config:
        background = slide_config.get('background', '#FFFFFF')
        background_color_bgr = parse_color(background)
    
    base_canvas = np.full((variables.resize_ht, variables.resize_wd, 3), background_color_bgr, dtype=np.uint8)
    variables.drawn_frame = base_canvas.copy()
    
    # Store background color in variables for use by eraser
    variables.background_color = background_color_bgr
    
    # Initialiser les données d'animation si export JSON est activé
    if variables.export_json:
        variables.animation_data = {
            "frames_written": [],
            "layer_info": []
        }
    
    # Calculate total exit animation duration to reserve from slide duration
    total_exit_duration = 0.0
    for layer in sorted_layers:
        exit_anim = layer.get('exit_animation', None)
        if exit_anim and exit_anim.get('type') != 'none':
            exit_duration = exit_anim.get('duration', 0.5)
            total_exit_duration += exit_duration
    
    # Reserve exit animation time from the slide duration budget
    total_exit_frames = int(total_exit_duration * variables.frame_rate)
    if total_exit_frames > 0:
        print(f"  ⏱️ Reserved for exit animations: {total_exit_duration:.2f}s ({total_exit_frames} frames)")
    
    # Dessiner chaque couche séquentiellement
    for layer_idx, layer in enumerate(sorted_layers):
        print(f"  🖌️ Dessin de la couche {layer_idx + 1}/{len(sorted_layers)}: " + 
              f"z_index={layer.get('z_index', 0)}")
        
        try:
            # Check if this is a text layer
            layer_type = layer.get('type', 'image')
            
            # Initialize original image dimensions (used for path_follow coordinate transformation)
            orig_layer_img_h, orig_layer_img_w = 0, 0
            
            if layer_type == 'text':
                # Render text to image
                text_config = layer.get('text_config', {})
                if not text_config or 'text' not in text_config:
                    print(f"    ⚠️ Configuration de texte manquante ou invalide")
                    continue
                
                # Backward compatibility: if layer.position is not set but text_config.position is,
                # use text_config.position as layer.position
                if 'position' not in layer and 'position' in text_config:
                    layer['position'] = text_config['position']
                
                # Display text config details for verification
                config_display = format_text_config_for_display(text_config)
                text_preview = text_config.get('text', '')[:MAX_TEXT_DISPLAY_LENGTH]
                print(f"    📝 Génération de texte: \"{text_preview}...\" {config_display}")
                
                # Calculate scaling factors for position adaptation (early for text layers)
                # Note: This is calculated again later for all layers, but text needs it here
                # to scale positions before rendering
                source_width = layer.get('source_width', variables.resize_wd)
                source_height = layer.get('source_height', variables.resize_ht)
                scale_x = variables.resize_wd / source_width
                scale_y = variables.resize_ht / source_height
                
                # Scale the font size by canvas resolution ratio (scale_x/scale_y)
                # but NOT by layer.scale (user's manual scaling)
                text_config_for_render = text_config.copy()
                # Support both 'font_size' and 'size' for backward compatibility
                original_size = text_config.get('font_size', text_config.get('size', 12))
                # Apply resolution scaling (scale_x) to adapt font size to target canvas
                # Use average of scale_x and scale_y to maintain aspect ratio
                resolution_scale = (scale_x + scale_y) / 2
                scaled_size = int(original_size * resolution_scale)
                text_config_for_render['size'] = scaled_size
  
                anchor_point = layer.get('anchor_point', None)
                layer_position = layer.get('position', None)
                
                if anchor_point == 'center' and layer_position:
                    # For center anchor, scale the layer position and use it in text rendering
                    scaled_position = {
                        'x': layer_position.get('x', 0) * scale_x,
                        'y': layer_position.get('y', 0) * scale_y
                    }
                    text_config_for_render['position'] = scaled_position
                    text_config_for_render['anchor_point'] = 'center'
                elif 'position' in text_config:
                    # Use text_config.position (backward compatibility) but scale it
                    original_pos = text_config['position']
                    text_config_for_render['position'] = {
                        'x': original_pos.get('x', 0) * scale_x,
                        'y': original_pos.get('y', 0) * scale_y
                    }
                else:
                    # No position specified, default to (0,0)
                    text_config_for_render['position'] = {'x': 0, 'y': 0}
                
                layer_img_original = render_text_to_image(
                    text_config_for_render,
                    variables.resize_wd,
                    variables.resize_ht
                )
            elif layer_type == 'shape':
                # Render shape to image
                shape_config = layer.get('shape_config', {})
                
                # Check if we need to auto-extract from SVG or use a template
                # However, if path_config is provided, use it instead of extracting from SVG
                svg_path = layer.get('svg_path', None)
                path_template_path = layer.get('path_template', None)
                path_config_from_layer = layer.get('path_config', None)
                
                if (svg_path or path_template_path) and path_config_from_layer is None:
                    # Handle URLs by downloading to temporary file (only for svg_path)
                    svg_temp_file = None
                    if svg_path:
                        print(f"    📄 Auto-extraction depuis SVG: {svg_path}")
                    
                    if svg_path and isinstance(svg_path, str) and (svg_path.startswith('http://') or svg_path.startswith('https://')):
                        try:
                            print(f"    📥 SVG téléchargé depuis URL: {svg_path}")
                            with tempfile.NamedTemporaryFile(delete=False, suffix='.svg') as tmp_file:
                                svg_temp_file = tmp_file.name
                                # Add timeout and size limit for security
                                # Use urllib with timeout context
                                import socket
                                import urllib.request
                                
                                # Create a request with timeout
                                req = urllib.request.Request(svg_path, headers={'User-Agent': 'Mozilla/5.0'})
                                with urllib.request.urlopen(req, timeout=30) as response:
                                    # Read in chunks to avoid memory issues
                                    chunk_size = 8192
                                    bytes_read = 0
                                    max_size = 10 * 1024 * 1024  # 10MB max
                                    
                                    with open(svg_temp_file, 'wb') as f:
                                        while True:
                                            chunk = response.read(chunk_size)
                                            if not chunk:
                                                break
                                            bytes_read += len(chunk)
                                            if bytes_read > max_size:
                                                raise ValueError(f"SVG file too large: >{max_size} bytes (max 10MB)")
                                            f.write(chunk)
                                
                                # Validate final file size
                                file_size = os.path.getsize(svg_temp_file)
                                if file_size > max_size:
                                    raise ValueError(f"SVG file too large: {file_size} bytes (max 10MB)")
                            svg_path = svg_temp_file
                        except Exception as e:
                            print(f"    ⚠️ Erreur lors du téléchargement SVG: {e}")
                            if svg_temp_file and os.path.exists(svg_temp_file):
                                try:
                                    os.unlink(svg_temp_file)
                                except OSError:
                                    pass
                            continue
                    elif svg_path:
                        # Resolve local SVG path
                        if not os.path.isabs(svg_path):
                            svg_path = os.path.join(base_path, svg_path)
                        
                        if not os.path.exists(svg_path):
                            print(f"    ⚠️ Fichier SVG introuvable: {svg_path}")
                            continue
                    
                    # Import path_template or path_extractor functions based on what's provided
                    # Priority: path_template > svg_path (for backward compatibility)
                    try:
                        # Check if a path_template is specified (new template-based system)
                        
                        if path_template_path:
                            # Use path_template system (new approach)
                            from path_template import get_path_config_from_template
                            
                            # Resolve template path
                            if not os.path.isabs(path_template_path):
                                path_template_path = os.path.join(base_path, path_template_path)
                            
                            if not os.path.exists(path_template_path):
                                print(f"    ⚠️ Fichier template introuvable: {path_template_path}")
                                continue
                            
                            print(f"    📦 Utilisation du template: {os.path.basename(path_template_path)}")
                            
                            # Get configuration parameters for template
                            layer_width = layer.get('width', variables.resize_wd)
                            layer_height = layer.get('height', variables.resize_ht)
                            scale_factor = layer.get('scale_factor', None)
                            maintain_aspect = layer.get('maintain_aspect', True)
                            center = layer.get('center', True)
                            reverse = layer.get('svg_reverse', False)  # Keep svg_reverse for consistency
                            
                            # Get transformation parameters
                            flip_x = layer.get('flipX', False)
                            flip_y = layer.get('flipY', False)
                            rotation = layer.get('rotation', 0)
                            
                            # Calculate scaling factors for position AND size adaptation if source dimensions are specified
                            # This ensures shapes render at correct size when target resolution differs from source
                            source_width = layer.get('source_width', variables.resize_wd)
                            source_height = layer.get('source_height', variables.resize_ht)
                            
                            # Validate source dimensions
                            if source_width <= 0 or source_height <= 0:
                                source_width = variables.resize_wd
                                source_height = variables.resize_ht
                            
                            scale_x = variables.resize_wd / source_width
                            scale_y = variables.resize_ht / source_height
                            
                            # Scale width and height from source resolution to target resolution
                            layer_width = layer_width * scale_x
                            layer_height = layer_height * scale_y
                            print(f"    📏 Dimensions scalées: {layer_width:.1f}x{layer_height:.1f} (source: {layer.get('width', variables.resize_wd):.1f}x{layer.get('height', variables.resize_ht):.1f}, scale: {scale_x:.3f}, {scale_y:.3f})")
                            
                            # Get position if specified
                            layer_position = layer.get('position', None)
                            template_position = None
                            if layer_position:
                                # Scale the position coordinates from source resolution to target resolution
                                template_position = (
                                    layer_position.get('x', 0) * scale_x,
                                    layer_position.get('y', 0) * scale_y
                                )
                                print(f"    📍 Position scalée: x={template_position[0]:.1f}, y={template_position[1]:.1f}")
                            
                            # Get points from template with transformations
                            points = get_path_config_from_template(
                                path_template_path,
                                width=layer_width,
                                height=layer_height,
                                scale_factor=scale_factor,
                                maintain_aspect=maintain_aspect,
                                center=center,
                                position=template_position,
                                reverse=reverse,
                                flip_x=flip_x,
                                flip_y=flip_y,
                                rotation=rotation
                            )
                            
                            print(f"    ✅ {len(points)} points obtenus du template")
                            
                            # Extract colors from template metadata if available
                            import json
                            with open(path_template_path, 'r') as f:
                                template_data = json.load(f)
                            colors = template_data.get('metadata', {}).get('colors', None)
                            
                        else:
                            # Fall back to path_extractor (old approach for backward compatibility)
                            from path_extractor import extract_path_points, extract_svg_colors
                            
                            # Extract configuration parameters
                            # Valeur par défaut réduite à 1 pour fidélité maximale (1 point par pixel)
                            # et améliorer la fidélité à l'image originale (maximum de points = tracé très très précis)
                            sampling_rate = layer.get('svg_sampling_rate', 1)
                            num_points = layer.get('svg_num_points', None)
                            # svg_reverse controls animation start point:
                            # - False: animation starts at path beginning (e.g., arrow tail)
                            # - True: animation starts at path end (e.g., arrow tip)
                            # This is useful for arrows pointing in different directions
                            reverse = layer.get('svg_reverse', False)
                            
                            # Try to get points from cache first for performance
                            points = None
                            cached_data = None
                            if SVG_CACHE_AVAILABLE:
                                svg_cache = get_svg_cache()
                                cached_data = svg_cache.get(svg_path, sampling_rate, reverse)
                                
                                if cached_data:
                                    print(f"    ⚡ Utilisation des points mis en cache (sampling={sampling_rate}, reverse={reverse})...")
                                    points = cached_data['points'].copy()
                                else:
                                    print(f"    🔍 Extraction des points (sampling={sampling_rate}, num_points={num_points}, reverse={reverse})...")
                            else:
                                print(f"    🔍 Extraction des points (sampling={sampling_rate}, num_points={num_points}, reverse={reverse})...")
                            
                            # Extract points if not in cache
                            if points is None:
                                points, _ = extract_path_points(svg_path, sampling_rate=sampling_rate, reverse=reverse)
                                
                                # Store in cache for future use (before any modifications like num_points sampling)
                                if SVG_CACHE_AVAILABLE and points:
                                    svg_cache.put(svg_path, sampling_rate, reverse, points)
                            
                            # Limit number of points if specified
                            if num_points and len(points) > num_points:
                                step = len(points) / num_points
                                points = [points[int(i * step)] for i in range(num_points)]
                                print(f"    📉 Points échantillonnés: {len(points)}")
                            
                            # Extract colors
                            colors = extract_svg_colors(svg_path)
                            
                            # Scale SVG points to match layer width/height if specified
                            # This ensures the SVG shape renders at the correct size
                            layer_width_raw = layer.get('width', None)
                            layer_height_raw = layer.get('height', None)
                            
                            # Calculate scaling factors for size adaptation if source dimensions are specified
                            # This ensures shapes render at correct size when target resolution differs from source
                            source_width = layer.get('source_width', variables.resize_wd)
                            source_height = layer.get('source_height', variables.resize_ht)
                            
                            # Validate source dimensions to prevent division by zero
                            if source_width <= 0 or source_height <= 0:
                                print(f"    ⚠️ Invalid source dimensions ({source_width}x{source_height}), using target dimensions")
                                source_width = variables.resize_wd
                                source_height = variables.resize_ht
                            
                            size_scale_x = variables.resize_wd / source_width
                            size_scale_y = variables.resize_ht / source_height
                            
                            # Apply scaling to layer dimensions
                            layer_width = layer_width_raw * size_scale_x if layer_width_raw is not None else None
                            layer_height = layer_height_raw * size_scale_y if layer_height_raw is not None else None
                            
                            if layer_width_raw is not None and layer_height_raw is not None:
                                print(f"    📏 Dimensions scalées: {layer_width:.1f}x{layer_height:.1f} (source: {layer_width_raw:.1f}x{layer_height_raw:.1f}, scale: {size_scale_x:.3f}, {size_scale_y:.3f})")
                            
                            if layer_width is not None and layer_height is not None and len(points) > 0:
                                # Use cached dimensions if available for better performance
                                if cached_data:
                                    svg_width = cached_data['original_width']
                                    svg_height = cached_data['original_height']
                                    svg_min_x = cached_data['original_min_x']
                                    svg_min_y = cached_data['original_min_y']
                                else:
                                    # Calculate bounding box of extracted SVG points
                                    xs = [p['x'] for p in points]
                                    ys = [p['y'] for p in points]
                                    svg_min_x, svg_max_x = min(xs), max(xs)
                                    svg_min_y, svg_max_y = min(ys), max(ys)
                                    svg_width = svg_max_x - svg_min_x
                                    svg_height = svg_max_y - svg_min_y
                                
                                # Prevent division by zero
                                if svg_width > 0 and svg_height > 0:
                                    # Check for non-uniform scaling that may cause distortion
                                    check_aspect_ratio_and_warn(svg_width, svg_height, layer_width, layer_height, "SVG")
                                    
                                    # Use the optimized scale_points function if available
                                    if SVG_CACHE_AVAILABLE and cached_data:
                                        print(f"    📏 SVG bounding box: {svg_width:.1f}x{svg_height:.1f}, mise à l'échelle vers {layer_width:.1f}x{layer_height:.1f}")
                                        points = scale_points(
                                            points, layer_width, layer_height,
                                            svg_width, svg_height, svg_min_x, svg_min_y
                                        )
                                    else:
                                        # Fallback to inline scaling
                                        svg_scale_x = layer_width / svg_width
                                        svg_scale_y = layer_height / svg_height
                                        
                                        print(f"    📏 SVG bounding box: {svg_width:.1f}x{svg_height:.1f}, mise à l'échelle vers {layer_width:.1f}x{layer_height:.1f} (scale: {svg_scale_x:.3f}, {svg_scale_y:.3f})")
                                        
                                        # Translate to origin and scale to target dimensions
                                        # This normalizes the SVG to start at (0,0) and fit layer dimensions
                                        points = [{**p, 
                                                  'x': (p['x'] - svg_min_x) * svg_scale_x,
                                                  'y': (p['y'] - svg_min_y) * svg_scale_y} 
                                                 for p in points]
                            
                            # Apply position offset if specified in layer
                            # This allows positioning SVG shapes at specific coordinates on the canvas
                            # without modifying the original SVG file
                            layer_position = layer.get('position', None)
                            if layer_position:
                                # Scale the position coordinates from source resolution to target resolution
                                offset_x = layer_position.get('x', 0) * size_scale_x
                                offset_y = layer_position.get('y', 0) * size_scale_y
                                print(f"    📍 Applying scaled position offset: x={offset_x:.1f}, y={offset_y:.1f} (source: {layer_position.get('x', 0)}, {layer_position.get('y', 0)}, scale: {size_scale_x:.3f}, {size_scale_y:.3f})")
                                # Apply offset to all points (preserve pen_up markers and other attributes)
                               
                                points = [{**p, 'x': p['x'] + offset_x, 'y': p['y'] + offset_y} for p in points]
                            
                            # Apply layer-level is_closed property if specified
                            # This allows setting closure marking when auto-extracting from SVG
                            # Only applies to pen_up points that don't already have is_closed set by the SVG extractor
                            layer_is_closed = layer.get('is_closed', None)
                            if layer_is_closed is not None:
                                print(f"    🔒 Layer is_closed property: {layer_is_closed}")
                                if layer_is_closed and len(points) > 0:
                                    # Find points with pen_up=True that don't already have is_closed defined
                                    # This respects the SVG extractor's closure detection
                                    pen_up_indices = [i for i, p in enumerate(points) if p.get('pen_up', False) and 'is_closed' not in p]
                                    
                                    if pen_up_indices:
                                        # Mark only pen_up points without existing is_closed value
                                        for idx in pen_up_indices:
                                            points[idx]['is_closed'] = True
                                        print(f"    ✅ Applied is_closed=True to {len(pen_up_indices)} pen_up point(s) without existing is_closed")
                                    # If no pen_up marker exists, add it to the last point
                                    elif len(points) > 1 and not any(p.get('pen_up', False) for p in points):
                                        points[-1]['pen_up'] = True
                                        points[-1]['is_closed'] = True
                                        print(f"    ✅ Added pen_up=True and is_closed=True to last point (index {len(points)-1})")
                            
                            # Store path_config in the layer (not in shape_config)
                            # The points should be in path_config at the layer level for path_follow animations
                            layer['path_config'] = points
                            
                            # Create shape_config from extracted data without the points
                            # The shape_config keeps metadata like colors but not the points themselves
                            shape_config = {
                                'shape': 'polygon',
                                "smooth_polygon": True,
                                'color': shape_config.get('color', colors.get('stroke', '#000000') if colors else '#000000'),
                                'stroke_width': shape_config.get('stroke_width', 2)
                            }
                            
                            # Add fill color if available
                            if 'fill_color' in layer.get('shape_config', {}):
                                shape_config['fill_color'] = layer['shape_config']['fill_color']
                            
                            # Store the shape_config back into the layer
                            layer['shape_config'] = shape_config
                            
                            print(f"    ✅ {len(points)} points extraits depuis SVG et stockés dans path_config")
                            
                            # Log is_closed markers in extracted points for debugging
                            points_with_is_closed = [i for i, p in enumerate(points) if p.get('is_closed', False)]
                            if points_with_is_closed:
                                print(f"    🔒 Points with is_closed=True: {len(points_with_is_closed)} point(s) at indices {points_with_is_closed[:5]}{'...' if len(points_with_is_closed) > 5 else ''}")
                            else:
                                print(f"    🔒 No points with is_closed=True found in extracted SVG")
                            
                            if colors:
                                if colors.get('fill'):
                                    print(f"    🎨 Couleur de remplissage: {colors['fill']}")
                                if colors.get('stroke'):
                                    print(f"    🎨 Couleur de contour: {colors['stroke']}")
                        
                        # Common logic for both path_template and path_extractor approaches
                        # Create or update shape_config if using path_template (which doesn't create it above)
                        if path_template_path:
                            # Store path_config in the layer for path_follow animations
                            layer['path_config'] = points
                            
                            # Get existing shape_config or create new one without points
                            existing_shape_config = layer.get('shape_config', {})
                            shape_config = {
                                'shape': 'polygon',
                                'smooth_polygon': True,
                                'color': existing_shape_config.get('color', colors.get('stroke', '#000000') if colors else '#000000'),
                                'stroke_width': existing_shape_config.get('stroke_width', 2),
                                'width': layer_width,
                                'height': layer_height
                            }
                            # Add fill color if available
                            if 'fill_color' in existing_shape_config:
                                shape_config['fill_color'] = existing_shape_config['fill_color']
                            
                            # Store the shape_config back into the layer
                            layer['shape_config'] = shape_config
                    
                    except ImportError:
                        print(f"    ⚠️ path_extractor module non disponible")
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                        continue
                    except Exception as e:
                        print(f"    ⚠️ Erreur lors de l'extraction SVG: {e}")
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                        continue
                    finally:
                        # Clean up temporary SVG file if it was created
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                
                # If path_config is provided directly in the layer, use it instead of SVG extraction
                # This allows users to provide pre-defined path points without needing an SVG file
                elif path_config_from_layer:
                    print(f"    📍 Using predefined path_config from layer configuration")
                    
                    # Process path_config to create shape_config with polygon
                    points = []
                    if isinstance(path_config_from_layer, list):
                        # Direct array format: [{"x": 1, "y": 2}, ...]
                        points = path_config_from_layer
                    elif isinstance(path_config_from_layer, dict) and 'points' in path_config_from_layer:
                        # Object format: {"points": [{"x": 1, "y": 2}, ...]}
                        points = path_config_from_layer['points']
                    
                    if points:
                        # Calculate scaling factors for size adaptation if source dimensions are specified
                        # This ensures shapes render at correct size when target resolution differs from source
                        source_width = layer.get('source_width', variables.resize_wd)
                        source_height = layer.get('source_height', variables.resize_ht)
                        
                        # Validate source dimensions
                        if source_width <= 0 or source_height <= 0:
                            print(f"    ⚠️ Invalid source dimensions ({source_width}x{source_height}), using target dimensions")
                            source_width = variables.resize_wd
                            source_height = variables.resize_ht
                        
                        size_scale_x = variables.resize_wd / source_width
                        size_scale_y = variables.resize_ht / source_height
                        
                        # Scale path_config points to match layer width/height if specified
                        layer_width_raw = layer.get('width', None)
                        layer_height_raw = layer.get('height', None)
                        
                        # Apply scaling to layer dimensions
                        layer_width = layer_width_raw * size_scale_x if layer_width_raw is not None else None
                        layer_height = layer_height_raw * size_scale_y if layer_height_raw is not None else None
                        
                        if layer_width_raw is not None and layer_height_raw is not None:
                            print(f"    📏 Dimensions scalées: {layer_width:.1f}x{layer_height:.1f} (source: {layer_width_raw:.1f}x{layer_height_raw:.1f}, scale: {size_scale_x:.3f}, {size_scale_y:.3f})")
                        
                        if layer_width is not None and layer_height is not None and len(points) > 0:
                            # Calculate bounding box of path_config points
                            xs = [p['x'] for p in points]
                            ys = [p['y'] for p in points]
                            path_min_x, path_max_x = min(xs), max(xs)
                            path_min_y, path_max_y = min(ys), max(ys)
                            path_width = path_max_x - path_min_x
                            path_height = path_max_y - path_min_y
                            
                            # Prevent division by zero
                            if path_width > 0 and path_height > 0:
                                # Check for non-uniform scaling that may cause distortion
                                check_aspect_ratio_and_warn(path_width, path_height, layer_width, layer_height, "path")
                                
                                # Scale to fit within specified layer dimensions
                                path_scale_x = layer_width / path_width
                                path_scale_y = layer_height / path_height
                                
                                print(f"    📏 Path bounding box: {path_width:.1f}x{path_height:.1f}, scaling to {layer_width:.1f}x{layer_height:.1f} (scale: {path_scale_x:.3f}, {path_scale_y:.3f})")
                                
                                # Translate to origin and scale to target dimensions
                                points = [{**p, 
                                          'x': (p['x'] - path_min_x) * path_scale_x,
                                          'y': (p['y'] - path_min_y) * path_scale_y} 
                                         for p in points]
                        
                        # Apply position offset if specified in layer
                        layer_position = layer.get('position', None)
                        if layer_position:
                            offset_x = layer_position.get('x', 0) * size_scale_x
                            offset_y = layer_position.get('y', 0) * size_scale_y
                            print(f"    📍 Applying scaled position offset: x={offset_x:.1f}, y={offset_y:.1f}")
                            points = [{**p, 'x': p['x'] + offset_x, 'y': p['y'] + offset_y} for p in points]
                        
                        # Store path_config in the layer (not in shape_config)
                        # The points should be in path_config at the layer level
                        layer['path_config'] = points
                        
                        # Create shape_config without points (only metadata)
                        # Preserve existing shape_config properties
                        polygon_config = {
                            'shape': 'polygon',
                            'smooth_polygon': True
                        }
                        # Only set defaults if not already present in shape_config
                        if 'color' not in shape_config:
                            polygon_config['color'] = '#000000'
                        if 'stroke_width' not in shape_config:
                            polygon_config['stroke_width'] = 2
                        
                        # Update shape_config while preserving other properties like fill_color
                        shape_config.update(polygon_config)
                        
                        # Store the shape_config back into the layer
                        layer['shape_config'] = shape_config
                        
                        print(f"    ✅ {len(points)} points loaded from path_config et stockés dans layer.path_config")
                    else:
                        print(f"    ⚠️ path_config is empty or invalid")
                        continue
                
                # If no SVG extraction or path_config, check that shape_config is valid
                if not shape_config or 'shape' not in shape_config:
                    print(f"    ⚠️ Configuration de forme manquante ou invalide")
                    continue
                
                shape_type = shape_config.get('shape', 'circle')
                print(f"    🔷 Génération de forme: {shape_type}")
                
                # For polygon shapes, temporarily add points from path_config for rendering
                # The points are stored in layer.path_config, not in shape_config
                render_config = shape_config.copy()
                if shape_type == 'polygon' and 'path_config' in layer:
                    render_config['points'] = layer['path_config']
                print(f"    🔷 Générateee : {shape_type}")
                
                layer_img_original = render_shape_to_image(
                    render_config,
                    variables.resize_wd,
                    variables.resize_ht
                )
            elif layer_type == 'arrow':
                # Render arrow with path animation
                arrow_config = layer.get('arrow_config', {})
                if not arrow_config or 'start' not in arrow_config or 'end' not in arrow_config:
                    print(f"    ⚠️ Configuration de flèche manquante ou invalide (start/end requis)")
                    continue
                
                print(f"    ➡️  Génération de flèche animée: start={arrow_config.get('start')}, end={arrow_config.get('end')}")
                # Create a white canvas for the arrow
                layer_img_original = np.ones((variables.resize_ht, variables.resize_wd, 3), dtype=np.uint8) * 255
                # Arrow will be drawn progressively in the drawing loop below
            elif layer_type == 'kivg':
                # Handle kivg layer type (SVG animation using kivg plugin)
                svg_path = layer.get('svg_path', '')
                if not svg_path:
                    print(f"    ⚠️ Configuration kivg manquante: svg_path requis")
                    continue
                
                svg_temp_file = None
                # Resolve svg path robustly: accept both local paths and http/https URLs
                try:
                    from path_extractor import handle_file_or_url
                    svg_local_path, is_temp = handle_file_or_url(svg_path)
                    svg_path = svg_local_path
                    if is_temp:
                        svg_temp_file = svg_local_path
                except Exception as e:
                    print(f"    ⚠️ Erreur lors du téléchargement SVG: {e}")
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
                    continue

                if not os.path.exists(svg_path):
                    print(f"    ⚠️ Fichier SVG introuvable: {svg_path}")
                    # Cleanup temp file if any
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
                    continue
                
                print(f"    🎨 Couche kivg: {os.path.basename(svg_path)}")
                
                # Check if kivg integration is available
                if not KIVG_INTEGRATION_AVAILABLE:
                    print(f"    ⚠️ Module kivg_integration non disponible. Utilisation du rendu SVG standard.")
                    # Fallback: render SVG as a static image using cairosvg
                    try:
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                            tmp_path = tmp_file.name
                            cairosvg.svg2png(url=svg_path, write_to=tmp_path, 
                                           output_width=variables.resize_wd, 
                                           output_height=variables.resize_ht)
                        layer_img_original = cv2.imread(tmp_path)
                        os.unlink(tmp_path)
                        if layer_img_original is None:
                            print(f"    ⚠️ Impossible de lire l'image SVG convertie")
                            continue
                    except Exception as e:
                        print(f"    ⚠️ Erreur lors de la conversion SVG: {e}")
                        continue
                else:
                    # Use kivg integration to draw the layer with animation
                    # This will generate frames directly to the video writer
                    from kivg_integration import draw_kivg_layer
                    
                    # Temporarily set video_writer on variables for draw_kivg_layer
                    variables.video_writer = variables.video_object
                    
                    try:
                        # Update the layer's svg_path to the downloaded local path so
                        # draw_kivg_layer uses a local file rather than the remote URL
                        original_layer_svg_path = layer.get('svg_path', None)
                        layer['svg_path'] = svg_path
                        success = draw_kivg_layer(
                            variables=variables,
                            layer=layer,
                            base_path=base_path,
                            hand_path=hand_path,
                            hand_mask_path=hand_mask_path
                        )
                    
                    finally:
                        # Ensure we clean up any temp svg downloaded for kivg
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                        # Restore original svg_path on the layer to avoid side effects
                        if original_layer_svg_path is not None:
                            layer['svg_path'] = original_layer_svg_path
                        else:
                            # Remove the key if it wasn't present originally
                            if 'svg_path' in layer:
                                del layer['svg_path']

                    if success:
                        # kivg layer was drawn successfully, skip the standard drawing loop
                        # Update drawn_frame with the last frame for consistency
                        print(f"    ✅ Animation kivg générée avec succès")
                    else:
                        print(f"    ⚠️ Échec de la génération de l'animation kivg")
                    continue  # Skip to next layer (kivg handles its own frame writing)
            else:
                # Charger l'image de la couche (URL ou chemin local)
                image_path = layer.get('image_path', '')
                
                # Résoudre chemin local si ce n'est pas une URL
                if not (image_path.startswith('http://') or image_path.startswith('https://')):
                    if not os.path.isabs(image_path):
                        image_path = os.path.join(base_path, image_path)
                
                # Charger l'image avec support URLs
                layer_img_original = load_image_from_url_or_path(image_path)
                if layer_img_original is None:
                    continue
                
                # Store original dimensions for path_follow coordinate transformation
                orig_layer_img_h, orig_layer_img_w = layer_img_original.shape[:2]
                
                # Check if we need to auto-extract path from SVG for path_follow animation
                # This allows images to follow SVG paths just like shapes do
                svg_path = layer.get('svg_path', None)
                if svg_path:
                    print(f"    📄 Auto-extraction depuis SVG pour image: {svg_path}")
                    
                    # Handle URLs by downloading to temporary file
                    svg_temp_file = None
                    if isinstance(svg_path, str) and (svg_path.startswith('http://') or svg_path.startswith('https://')):
                        try:
                            print(f"    📥 SVG téléchargé depuis URL: {svg_path}")
                            with tempfile.NamedTemporaryFile(delete=False, suffix='.svg') as tmp_file:
                                svg_temp_file = tmp_file.name
                                # Add timeout and size limit for security
                                # Use urllib with timeout context
                                import socket
                                import urllib.request
                                
                                # Create a request with timeout
                                req = urllib.request.Request(svg_path, headers={'User-Agent': 'Mozilla/5.0'})
                                with urllib.request.urlopen(req, timeout=30) as response:
                                    # Read in chunks to avoid memory issues
                                    chunk_size = 8192
                                    bytes_read = 0
                                    max_size = 10 * 1024 * 1024  # 10MB max
                                    
                                    with open(svg_temp_file, 'wb') as f:
                                        while True:
                                            chunk = response.read(chunk_size)
                                            if not chunk:
                                                break
                                            bytes_read += len(chunk)
                                            if bytes_read > max_size:
                                                raise ValueError(f"SVG file too large: >{max_size} bytes (max 10MB)")
                                            f.write(chunk)
                                
                                # Validate final file size
                                file_size = os.path.getsize(svg_temp_file)
                                if file_size > max_size:
                                    raise ValueError(f"SVG file too large: {file_size} bytes (max 10MB)")
                            svg_path = svg_temp_file
                        except Exception as e:
                            print(f"    ⚠️ Erreur lors du téléchargement SVG: {e}")
                            if svg_temp_file and os.path.exists(svg_temp_file):
                                try:
                                    os.unlink(svg_temp_file)
                                except OSError:
                                    pass
                            # Continue without path extraction
                            svg_path = None
                    
                    if svg_path:
                        # Resolve local path
                        if not os.path.isabs(svg_path):
                            svg_path = os.path.join(base_path, svg_path)
                        
                        if not os.path.exists(svg_path):
                            print(f"    ⚠️ Fichier SVG introuvable: {svg_path}")
                        else:
                            # Check if a path_template is specified (new template-based system)
                            path_template_path = layer.get('path_template', None)
                            
                            try:
                                if path_template_path:
                                    # Use path_template system (new approach)
                                    from path_template import get_path_config_from_template
                                    
                                    # Resolve template path
                                    if not os.path.isabs(path_template_path):
                                        path_template_path = os.path.join(base_path, path_template_path)
                                    
                                    if not os.path.exists(path_template_path):
                                        print(f"    ⚠️ Fichier template introuvable: {path_template_path}")
                                    else:
                                        print(f"    📦 Utilisation du template: {os.path.basename(path_template_path)}")
                                        
                                        # Get configuration parameters for template
                                        layer_width = layer.get('width', variables.resize_wd)
                                        layer_height = layer.get('height', variables.resize_ht)
                                        scale_factor = layer.get('scale_factor', None)
                                        maintain_aspect = layer.get('maintain_aspect', True)
                                        center = layer.get('center', True)
                                        reverse = layer.get('svg_reverse', False)
                                        
                                        # Get transformation parameters
                                        flip_x = layer.get('flipX', False)
                                        flip_y = layer.get('flipY', False)
                                        rotation = layer.get('rotation', 0)
                                        
                                        # Calculate scaling factors for position adaptation
                                        source_width = layer.get('source_width', variables.resize_wd)
                                        source_height = layer.get('source_height', variables.resize_ht)
                                        
                                        # Validate source dimensions
                                        if source_width <= 0 or source_height <= 0:
                                            source_width = variables.resize_wd
                                            source_height = variables.resize_ht
                                        
                                        scale_x = variables.resize_wd / source_width
                                        scale_y = variables.resize_ht / source_height
                                        
                                        # Get position if specified
                                        layer_position = layer.get('position', None)
                                        template_position = None
                                        if layer_position:
                                            # Scale the position coordinates from source resolution to target resolution
                                            template_position = (
                                                layer_position.get('x', 0) * scale_x,
                                                layer_position.get('y', 0) * scale_y
                                            )
                                            print(f"    📍 Position scalée: x={template_position[0]:.1f}, y={template_position[1]:.1f}")
                                        
                                        # Get points from template with transformations
                                        points = get_path_config_from_template(
                                            path_template_path,
                                            width=layer_width,
                                            height=layer_height,
                                            scale_factor=scale_factor,
                                            maintain_aspect=maintain_aspect,
                                            center=center,
                                            position=template_position,
                                            reverse=reverse,
                                            flip_x=flip_x,
                                            flip_y=flip_y,
                                            rotation=rotation
                                        )
                                        
                                        # Store the path_config in the layer for path_follow animation
                                        layer['path_config'] = points
                                        
                                        print(f"    ✅ {len(points)} points obtenus du template pour path_follow sur image")
                                
                                else:
                                    # Fall back to path_extractor (old approach for backward compatibility)
                                    from path_extractor import extract_path_points
                                    
                                    # Extract configuration parameters
                                    # Valeur par défaut réduite à 1 pour fidélité maximale (1 point par pixel)
                                    # et améliorer la fidélité à l'image originale (maximum de points = tracé très très précis)
                                    sampling_rate = layer.get('svg_sampling_rate', 1)
                                    num_points = layer.get('svg_num_points', None)
                                    reverse = layer.get('svg_reverse', False)
                                    
                                    print(f"    🔍 Extraction des points (sampling={sampling_rate}, num_points={num_points}, reverse={reverse})...")
                                    
                                    # Extract points (reverse parameter controls animation direction)
                                    points = extract_path_points(svg_path, sampling_rate, reverse)
                                    
                                    # Limit number of points if specified
                                    if num_points and len(points) > num_points:
                                        step = len(points) / num_points
                                        points = [points[int(i * step)] for i in range(num_points)]
                                        print(f"    📉 Points échantillonnés: {len(points)}")
                                    
                                    # Calculate scaling factors for position adaptation if source dimensions are specified
                                    source_width = layer.get('source_width', variables.resize_wd)
                                    source_height = layer.get('source_height', variables.resize_ht)
                                    
                                    # Validate source dimensions to prevent division by zero
                                    if source_width <= 0 or source_height <= 0:
                                        print(f"    ⚠️ Invalid source dimensions ({source_width}x{source_height}), using target dimensions")
                                        source_width = variables.resize_wd
                                        source_height = variables.resize_ht
                                    
                                    scale_x = variables.resize_wd / source_width
                                    scale_y = variables.resize_ht / source_height
                                    
                                    # Apply position offset if specified in layer
                                    layer_position = layer.get('position', None)
                                    if layer_position:
                                        # Scale the position coordinates from source resolution to target resolution
                                        offset_x = layer_position.get('x', 0) * scale_x
                                        offset_y = layer_position.get('y', 0) * scale_y
                                        print(f"    📍 Applying scaled position offset: x={offset_x:.1f}, y={offset_y:.1f} (source: {layer_position.get('x', 0)}, {layer_position.get('y', 0)}, scale: {scale_x:.3f}, {scale_y:.3f})")
                                        # Apply offset to all points
                                        points = [{'x': p['x'] + offset_x, 'y': p['y'] + offset_y} for p in points]
                                    
                                    # Store the path_config in the layer for path_follow animation
                                    layer['path_config'] = points
                                    
                                    print(f"    ✅ {len(points)} points extraits depuis SVG pour path_follow sur image")
                            
                            except ImportError:
                                print(f"    ⚠️ Module path_template ou path_extractor non disponible")
                            except Exception as e:
                                print(f"    ⚠️ Erreur lors de l'extraction: {e}")
                            finally:
                                # Clean up temporary file if it exists
                                if svg_temp_file and os.path.exists(svg_temp_file):
                                    try:
                                        os.unlink(svg_temp_file)
                                    except OSError:
                                        pass

            # Calculer les facteurs d'échelle pour la projection
            # Si les layers sont définis pour une résolution source différente
            source_width = layer.get('source_width', variables.resize_wd)
            source_height = layer.get('source_height', variables.resize_ht)
            scale_x = variables.resize_wd / source_width
            scale_y = variables.resize_ht / source_height
            
            # Appliquer l'échelle du layer + l'échelle de projection
            # Only for image layers (text/shape/arrow already render at target size)
            layer_scale = layer.get('scale', 1.0)
            combined_scale_x = layer_scale * scale_x
            combined_scale_y = layer_scale * scale_y
            
            if layer_img_original is None:
                # For modes like follow_svg_path where image might be generated dynamically or not needed
                # Create a dummy transparent image to prevent errors
                layer_img_original = np.zeros((variables.resize_ht, variables.resize_wd, 4), dtype=np.uint8)

            if layer_type not in ['text', 'shape', 'arrow'] and (combined_scale_x != 1.0 or combined_scale_y != 1.0):
                new_width = int(layer_img_original.shape[1] * combined_scale_x)
                new_height = int(layer_img_original.shape[0] * combined_scale_y)
                if new_width > 0 and new_height > 0:
                    layer_img_original = cv2.resize(layer_img_original, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            
            # Obtenir position et opacité avec adaptation proportionnelle
            position_raw = layer.get('position', {'x': 0, 'y': 0})
            # Normalize position to handle string values like "center"
            position = normalize_position(position_raw, variables.resize_wd, variables.resize_ht)
            
            # For text/shape/arrow layers, positioning is handled internally during rendering
            # so we don't apply an additional offset here (same as compose_layers function)
            if layer_type in ['text', 'shape', 'arrow']:
                x_offset = 0
                y_offset = 0
            else:
                # For image layers, apply the position offset
                x_offset = position.get('x', 0) * scale_x
                y_offset = position.get('y', 0) * scale_y
            
            opacity = layer.get('opacity', 1.0)
            layer_skip_rate = layer.get('skip_rate', variables.object_skip_rate)
            
            # Placement pixel-perfect : arrondir coordonnées et dimensions
            layer_full = base_canvas.copy()
            layer_h = int(round(layer_img_original.shape[0]))
            layer_w = int(round(layer_img_original.shape[1]))
            x_offset = int(round(x_offset))
            y_offset = int(round(y_offset))
        
            # Calculer les limites pour copier la couche
            x1 = max(0, x_offset)
            y1 = max(0, y_offset)
            x2 = min(variables.resize_wd, x_offset + layer_w)
            y2 = min(variables.resize_ht, y_offset + layer_h)

            lx1 = max(0, -x_offset)
            ly1 = max(0, -y_offset)
            lx2 = lx1 + (x2 - x1)
            ly2 = ly1 + (y2 - y1)
            
            if x2 > x1 and y2 > y1:
                source_slice = layer_img_original[ly1:ly2, lx1:lx2]
                target_slice = layer_full[y1:y2, x1:x2]
                
                if source_slice.shape[2] == 4:
                    # Alpha blending for RGBA source
                    alpha = source_slice[:, :, 3] / 255.0
                    alpha = np.expand_dims(alpha, axis=2)
                    
                    # Blend: source * alpha + target * (1 - alpha)
                    blended = (source_slice[:, :, :3] * alpha + target_slice * (1.0 - alpha)).astype(np.uint8)
                    layer_full[y1:y2, x1:x2] = blended
                else:
                    # Direct assignment for BGR source
                    layer_full[y1:y2, x1:x2] = source_slice
            
            # Pré-traiter cette couche pour l'animation
            layer_vars = AllVariables(
                frame_rate=variables.frame_rate,
                resize_wd=variables.resize_wd,
                resize_ht=variables.resize_ht,
                split_len=variables.split_len,
                object_skip_rate=layer_skip_rate,
                bg_object_skip_rate=variables.bg_object_skip_rate,
                end_gray_img_duration_in_sec=0,  # Pas de pause entre les couches
                export_json=False,  # Géré globalement
                watermark_path=None  # Pas de watermark sur chaque couche
            )
            
            layer_vars = preprocess_image(img=layer_full, variables=layer_vars)
            layer_vars.hand_ht = hand_ht
            layer_vars.hand_wd = hand_wd
            layer_vars.hand = hand
            layer_vars.hand_mask = hand_mask
            layer_vars.hand_mask_inv = hand_mask_inv
            layer_vars.video_object = variables.video_object
            layer_vars.drawn_frame = variables.drawn_frame.copy()
            
            # Get layer mode and animations
            layer_mode = layer.get('mode', 'draw')  # 'draw', 'eraser', or 'static'
            
            # Check for entrance animation type early (needed for hand exit animation later)
            entrance_anim = layer.get('entrance_animation', None)
            is_push_animation = entrance_anim and entrance_anim.get('type', '').startswith('push_from_')
            
            # Check if eraser_config exists and is enabled, override mode if necessary
            eraser_config = layer.get('eraser_config', None)
            if eraser_config and eraser_config.get('enabled', False) and layer_mode == 'draw':
                # If eraser is enabled and mode wasn't explicitly set, use eraser mode
                layer_mode = 'eraser'
            
            entrance_anim = layer.get('entrance_animation', None)
            exit_anim = layer.get('exit_animation', None)
            # Support both 'morph' and 'morphing_config' keys
            morph_config = layer.get('morph', layer.get('morphing_config', None))
            path_anim = layer.get('path_animation', None)
            
            # Save canvas state before drawing this layer
            # This allows us to restore it if the layer has an exit animation
            canvas_before_layer = variables.drawn_frame.copy()
            
            # Check if we need to morph from previous layer
            if layer_idx > 0 and morph_config and morph_config.get('enabled', False):
                # Generate morph frames from previous drawn frame to current layer
                morph_duration = morph_config.get('duration', 0.5)
                morph_frames_count = int(morph_duration * variables.frame_rate)
                print(f"    🔄 Morphing from previous layer ({morph_frames_count} frames)...")
                
                # Use the current layer as target for morph
                prev_frame = variables.drawn_frame.copy()
                
                # Create a preview of what this layer will look like
                target_preview = prev_frame.copy()
                if x2 > x1 and y2 > y1:
                    if opacity < 1.0:
                        target_region = target_preview[y1:y2, x1:x2]
                        layer_region = layer_img_original[ly1:ly2, lx1:lx2]
                        blended = cv2.addWeighted(target_region, 1 - opacity, layer_region, opacity, 0)
                        target_preview[y1:y2, x1:x2] = blended
                    else:
                        target_preview[y1:y2, x1:x2] = layer_img_original[ly1:ly2, lx1:lx2]
                
                morph_frames = generate_morph_frames(prev_frame, target_preview, morph_frames_count)
                for morph_frame in morph_frames:
                    if variables.watermark_path:
                        morph_frame = apply_watermark(
                            morph_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(morph_frame)
                    variables.frames_written += 1
                
                # Update drawn_frame to the final morphed state
                # This ensures the previous layer is fully transitioned and replaced
                if morph_frames:
                    variables.drawn_frame = morph_frames[-1].copy()
            
            # Entrance animation (calculated later after mode determination)
            
            # Dessiner cette couche selon le mode
            if layer_mode == 'static':
                # Mode statique: afficher l'image directement sans animation de dessin
                print(f"    📷 Mode statique (pas d'animation de dessin)")
                layer_vars.drawn_frame = layer_full.copy()
                # No drawing animation, frames_written stays 0 for this layer drawing
            elif layer_mode == 'eraser' and eraser is not None:
                # Mode eraser: utiliser l'eraser
                print(f"    🧹 Mode eraser")
                # Use text-specific drawing for text layers, tile-based for images
                if layer_type == 'text':
                    text_config = layer.get('text_config', {})
                    text_animation_type = text_config.get('animation_type', 'handwriting')
                    
                    # Removed: character_by_character and word_by_word animation types
                    # Now only support svg_path and default handwriting
                    
                    # Always use zigzag eraser for text in eraser mode (looks more realistic)
                    draw_eraser_zigzag(
                        variables=layer_vars,
                        skip_rate=layer_skip_rate,
                        eraser=eraser,
                        eraser_mask_inv=eraser_mask_inv,
                        eraser_ht=eraser_ht,
                        eraser_wd=eraser_wd
                    )
            elif layer_mode == 'eraser_smart':
                # Mode eraser intelligent avec détection de superposition
                print(f"    🧹✨ Mode intelligent eraser")
                if INTELLIGENT_ERASER_AVAILABLE:
                    # Use the intelligent eraser functionality
                    # For now, use standard eraser but with overlap detection warnings
                    print(f"    ℹ️  Intelligent eraser features enabled")
                    # Fall back to standard eraser drawing for actual animation
                    if eraser is not None:
                        # Always use zigzag eraser for text in eraser mode (looks more realistic)
                        if layer_type == 'text':
                            draw_eraser_zigzag(
                                variables=layer_vars,
                                skip_rate=layer_skip_rate,
                                eraser=eraser,
                                eraser_mask_inv=eraser_mask_inv,
                                eraser_ht=eraser_ht,
                                eraser_wd=eraser_wd
                            )
                        else:
                            draw_eraser_zigzag(
                                variables=layer_vars,
                                skip_rate=layer_skip_rate,
                                eraser=eraser,
                                eraser_mask_inv=eraser_mask_inv,
                                eraser_ht=eraser_ht,
                                eraser_wd=eraser_wd
                            )
                else:
                    print(f"    ⚠️  Intelligent eraser module not available, using standard eraser")
                    if eraser is not None:
                        # Always use zigzag eraser for text in eraser mode (looks more realistic)
                        if layer_type == 'text':
                            draw_eraser_zigzag(
                                variables=layer_vars,
                                skip_rate=layer_skip_rate,
                                eraser=eraser,
                                eraser_mask_inv=eraser_mask_inv,
                                eraser_ht=eraser_ht,
                                eraser_wd=eraser_wd
                            )
                        else:
                            draw_eraser_zigzag(
                                variables=layer_vars,
                                skip_rate=layer_skip_rate,
                                eraser=eraser,
                                eraser_mask_inv=eraser_mask_inv,
                                eraser_ht=eraser_ht,
                                eraser_wd=eraser_wd
                            )
            elif layer_mode == 'eraser_coloring':
                # Mode eraser coloring: effacer l'intérieur de la forme (comme le coloriage)
                print(f"    🧹 Mode eraser coloring (remplissage)")
                
                # Use the coloring logic but with eraser
                draw_coloriage(
                    layer_vars,
                    object_mask=None,
                    skip_rate=layer.get('skip_rate', 5),
                    black_pixel_threshold=10,
                    coloriage_pattern=layer.get('coloriage_pattern', 'diagonal'),
                    is_eraser=True,
                    eraser=eraser,
                    eraser_mask_inv=eraser_mask_inv,
                    eraser_ht=eraser_ht,
                    eraser_wd=eraser_wd
                )

            elif layer_mode == 'flood_fill':
                # Mode flood fill: remplir les régions progressivement
                print(f"    🎨 Mode flood fill")
                # Only tile-based for images (text doesn't support flood fill yet)
                if layer_type == 'text':
                    print(f"    ⚠️  Flood fill not supported for text layers, using handwriting instead")
                    text_config = layer.get('text_config', {})
                    text_animation_type = text_config.get('animation_type', 'handwriting')
                    
                    if text_animation_type == 'svg_path' or text_config.get('use_svg_paths', False):
                        draw_svg_path_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                    else:
                        draw_text_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                else:
                    draw_masked_object(
                        variables=layer_vars,
                        skip_rate=layer_skip_rate,
                        mode='flood_fill'
                    )
            elif layer_mode == 'coloriage':
                # Mode coloriage: colorier progressivement
                coloriage_pattern = layer.get('coloriage_pattern', 'diagonal')  # 'diagonal' or 'horizontal'
                print(f"    🖍️  Mode coloriage ({coloriage_pattern})")
                # Only tile-based for images (text doesn't support coloriage yet)
                if layer_type == 'text':
                    print(f"    ⚠️  Coloriage not supported for text layers, using handwriting instead")
                    text_config = layer.get('text_config', {})
                    text_animation_type = text_config.get('animation_type', 'handwriting')
                    
                    if text_animation_type == 'svg_path' or text_config.get('use_svg_paths', False):
                        draw_svg_path_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                    else:
                        draw_text_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                else:
                    draw_masked_object(
                        variables=layer_vars,
                        skip_rate=layer_skip_rate,
                        mode='coloriage',
                        coloriage_pattern=coloriage_pattern
                    )
            elif layer_mode == 'path_follow_then_color':
                # Mode path follow with autonomous coloring
                coloriage_pattern = layer.get('coloriage_pattern', 'diagonal')  # 'diagonal', 'horizontal', or 'vertical'
                path_config = layer.get('path_config', None)
                print(f"    ✍️  Mode path follow then color (pattern: {coloriage_pattern})")
                # Only for images (text doesn't support this mode)
                if layer_type == 'text':
                    print(f"    ⚠️  Path follow then color not supported for text layers, using handwriting instead")
                    text_config = layer.get('text_config', {})
                    text_animation_type = text_config.get('animation_type', 'handwriting')
                    
                    if text_animation_type == 'svg_path' or text_config.get('use_svg_paths', False):
                        draw_svg_path_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                    else:
                        draw_text_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                else:
                    draw_masked_object(
                        variables=layer_vars,
                        skip_rate=layer_skip_rate,
                        mode='path_follow_then_color',
                        coloriage_pattern=coloriage_pattern,
                        path_config=path_config,
                        svg_path=layer.get('svg_path')
                    )
            elif layer_mode == 'morph':
                # Mode morphing: transition fluide entre couches
                print(f"    🔄 Mode morphing")
                if LAYER_MORPHING_AVAILABLE:
                    print(f"    ℹ️  Layer morphing features enabled")
                    # Morphing is typically handled at scene level, not individual layer level
                    # For individual layer, just show it static
                    layer_vars.drawn_frame = layer_full.copy()
                else:
                    print(f"    ⚠️  Layer morphing module not available, showing layer static")
                    layer_vars.drawn_frame = layer_full.copy()
            else:
                # Mode normal: dessiner avec la main
                # Use text-specific drawing for text layers, tile-based for images
                if layer_type == 'text':
                    text_config = layer.get('text_config', {})
                    
                    # Check animation type for text
                    text_animation_type = text_config.get('animation_type', 'handwriting')
                    
                    # Removed: character_by_character and word_by_word animation types
                    # Now only support svg_path and default handwriting
                    
                    if text_animation_type == 'svg_path' or text_config.get('use_svg_paths', False):
                        print(f"    ✍️  Mode handwriting (SVG path-based)")
                        # Use SVG path-based drawing (opt-in)
                        draw_svg_path_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                    else:
                        # Default: column-based handwriting
                        print(f"    ✍️  Mode handwriting (text)")
                        draw_text_handwriting(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode='draw',
                            text_config=text_config
                        )
                elif layer_type == 'arrow':
                    # Draw arrow progressively as a path animation
                    arrow_config = layer.get('arrow_config', {})
                    print(f"    ➡️  Dessin progressif de la flèche")
                    
                    # Calculate number of frames for arrow drawing
                    arrow_duration = arrow_config.get('duration', 2.0)  # default 2 seconds
                    arrow_frames = int(arrow_duration * variables.frame_rate)
                    
                    # Draw arrow progressively
                    for frame_idx in range(arrow_frames):
                        progress = (frame_idx + 1) / arrow_frames
                        
                        # Draw arrow on current frame
                        frame_with_arrow = draw_arrow_progressive(
                            layer_vars.drawn_frame.copy(),
                            arrow_config,
                            progress,
                            variables.resize_wd,
                            variables.resize_ht
                        )
                        
                        layer_vars.drawn_frame = frame_with_arrow
                        
                        # Apply watermark if configured
                        if variables.watermark_path:
                            frame_with_arrow = apply_watermark(
                                frame_with_arrow, variables.watermark_path,
                                variables.watermark_position, variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        
                        # Write frame to video
                        variables.video_object.write(frame_with_arrow)
                        layer_vars.frames_written += 1
                else:
                    # Get path_config if available
                    path_config = layer.get('path_config', None)
                    
                    # Get reveal mode parameters for path_follow mode
                    reveal_mode = layer.get('reveal_mode', False)
                    reveal_radius = layer.get('reveal_radius', PATH_FOLLOW_DEFAULT_REVEAL_RADIUS)
                    
                    # For shape layers, automatically use path_follow animation for point-by-point drawing
                    # if mode is 'draw' or 'path_follow'
                    if layer_type == 'shape' and layer_mode in ('draw', 'path_follow'):
                        shape_config = layer.get('shape_config', {})
                        shape_type = shape_config.get('shape', 'circle')
                        
                        # If path_config is already available from the layer, use it
                        if path_config is not None:
                            print(f"    🔄 Utilisation automatique de path_follow avec path_config prédéfini ({len(path_config)} points)")
                        # For polygon shapes with predefined points, use those points directly
                        elif shape_type == 'polygon' and 'points' in shape_config:
                            # Convert polygon points to path_config format for path_follow
                            polygon_points = shape_config['points']
                            # Handle both formats: [[x, y], ...] or [{"x": x, "y": y}, ...]
                            if polygon_points and isinstance(polygon_points[0], dict):
                                # Already in dict format (from SVG extraction), preserve all fields including pen_up
                                path_config = polygon_points
                            else:
                                # Convert from 2D array format [[x, y], ...]
                                path_config = [{'x': int(p[0]), 'y': int(p[1])} for p in polygon_points]
                            print(f"    🔄 Utilisation automatique de path_follow pour polygon avec {len(path_config)} points")
                        else:
                            # For non-polygon shapes (circle, rectangle, triangle, line, etc.),
                            # switch to path_follow mode and let draw_path_follow extract points from the rendered shape
                            print(f"    🔄 Utilisation automatique de path_follow pour {shape_type} (extraction de points depuis le rendu)")
                        
                        # Switch to path_follow mode for point-by-point animation
                        layer_mode = 'path_follow'
                        
                        # Apply smoothing to the path if it exists
                        if path_config:
                            print(f"    ✨ Smoothing path with {len(path_config)} points...")
                            path_config = _smooth_path_config(path_config, angle_threshold=20)
                            print(f"    ✅ Path smoothed, new length: {len(path_config)}")
                    
                    # For image layers with path_config, automatically use path_follow animation
                    # if mode is 'draw' (similar to shape layers)
                    if layer_type == 'image' and layer_mode == 'draw' and path_config:
                        layer_mode = 'path_follow'  # Switch to path_follow mode
                        print(f"    🔄 Utilisation automatique de path_follow pour image avec {len(path_config)} points")
                    
                    # If path_follow mode with path_config and an image, we need to transform
                    # the path coordinates from the original image space to the canvas space
                    if path_config and layer_type == 'image' and orig_layer_img_w > 0:
                        # Calculate how the image was transformed:
                        # 1. The original image (orig_layer_img_w x orig_layer_img_h) was scaled
                        # 2. Then placed at offset (x_offset, y_offset) on the canvas
                        # 3. The actual region on canvas is (x1, y1) to (x2, y2)
                        
                        # Scale factors from original image to placed region on canvas
                        scale_factor_x = (x2 - x1) / orig_layer_img_w if orig_layer_img_w > 0 else 1.0
                        scale_factor_y = (y2 - y1) / orig_layer_img_h if orig_layer_img_h > 0 else 1.0
                        
                        print(f"    📍 Transforming path points: orig=({orig_layer_img_w}x{orig_layer_img_h}), " +
                              f"canvas region=({x1},{y1})-({x2},{y2}), scale=({scale_factor_x:.3f},{scale_factor_y:.3f})")
                        
                        # Transform path points while preserving all attributes (like pen_up markers)
                        if isinstance(path_config, list):
                            transformed_path_config = []
                            for point in path_config:
                                # Create a copy of the point dict with transformed coordinates
                                # but preserve all other attributes (pen_up, etc.)
                                transformed_point = {**point}  # Copy all fields
                                transformed_point['x'] = int(round(point['x'] * scale_factor_x + x1))
                                transformed_point['y'] = int(round(point['y'] * scale_factor_y + y1))
                                transformed_path_config.append(transformed_point)
                            path_config = transformed_path_config
                        elif isinstance(path_config, dict) and 'points' in path_config:
                            transformed_points = []
                            for point in path_config['points']:
                                # Create a copy of the point dict with transformed coordinates
                                # but preserve all other attributes (pen_up, etc.)
                                transformed_point = {**point}  # Copy all fields
                                transformed_point['x'] = int(round(point['x'] * scale_factor_x + x1))
                                transformed_point['y'] = int(round(point['y'] * scale_factor_y + y1))
                                transformed_points.append(transformed_point)
                            # Maintain the dict structure with 'points' key
                            path_config = {'points': transformed_points}
                            
                    
                    # Get final fill configuration for path_follow mode
                    final_fill_color = layer.get('final_fill_color', None)
                    apply_final_fill = layer.get('apply_final_fill', True)
                    
                    # Parse color if provided as string
                    if final_fill_color is not None:
                        if isinstance(final_fill_color, str):
                            # Support hex color format
                            final_fill_color = parse_color(final_fill_color)
                    
                    # Get stroke color from shape_config
                    stroke_color = (0, 0, 0)  # Default to black
                    if 'shape_config' in layer:
                        shape_color = layer['shape_config'].get('color', '#000000')
                        if isinstance(shape_color, str):
                            stroke_color = parse_color(shape_color)
                        elif isinstance(shape_color, (list, tuple)) and len(shape_color) == 3:
                            # Already in BGR format
                            stroke_color = tuple(shape_color)
                    
                    if layer_mode != 'follow_svg_path':
                        draw_masked_object(
                            variables=layer_vars,
                            skip_rate=layer_skip_rate,
                            mode=layer_mode,
                            path_config=path_config,
                            reveal_mode=reveal_mode,
                            reveal_radius=reveal_radius,
                            final_fill_color=final_fill_color,
                            apply_final_fill=apply_final_fill,
                            stroke_color=stroke_color,
                            svg_path=layer.get('svg_path')
                        )
                    else:
                        # For follow_svg_path, we skip the standard drawing as it's handled by the entrance animation
                        # We just need to ensure the frame is initialized (it is, as drawn_frame copy)
                        pass
            
            # Accumulate frame count from this layer
            variables.frames_written += layer_vars.frames_written
            
            # Extract the drawn layer content from the positioned region
            # layer_vars.drawn_frame contains the drawing from layer_full (which was positioned)
            # We need to extract only the content region and place it at the correct position
            
            # For text/shape/arrow layers, we need to find the bounding box of the content
            # because positioning is already embedded in the rendering
            if layer_type in ['text', 'shape', 'arrow']:
                # Find bounding box of non-white pixels
                gray = cv2.cvtColor(layer_vars.drawn_frame, cv2.COLOR_BGR2GRAY)
                content_mask = gray < 250
                if np.any(content_mask):
                    ys, xs = np.where(content_mask)
                    content_x1, content_y1 = xs.min(), ys.min()
                    content_x2, content_y2 = xs.max() + 1, ys.max() + 1
                    layer_drawn_region = layer_vars.drawn_frame[content_y1:content_y2, content_x1:content_x2]
                    # Update position to actual content position for transform animation
                    layer_content_pos = {'x': content_x1, 'y': content_y1}
                else:
                    # No content found, use a white pixel
                    layer_drawn_region = np.ones((1, 1, 3), dtype=np.uint8) * 255
                    layer_content_pos = {'x': 0, 'y': 0}
            else:
                # For image layers, use the original full image to allow off-screen movement
                # This ensures that parts of the image that were initially off-screen
                # are available during the transform animation
                layer_drawn_region = layer_img_original
                layer_content_pos = {'x': x_offset, 'y': y_offset}
            
            # Create mask for this layer's content (from the original layer image position)
            layer_mask = np.any(layer_full < 250, axis=2).astype(np.float32)
            layer_mask_3d = layer_mask[:, :, np.newaxis]
            
            # Capture background before layer is permanently added (for transform animations)
            background_before_layer = variables.drawn_frame.copy()

            # Apply entrance animation only for static mode (not for draw modes with progressive animation)
            # In draw mode, the progressive drawing itself is the animation, so entrance_animation is not applied
            # EXCEPTION: follow_svg_path animation type is treated as an entrance animation but replaces the main drawing
            if entrance_anim and entrance_anim.get('type') != 'none' and (layer_mode == 'static' or entrance_anim.get('type') == 'follow_svg_path'):
                # For follow_svg_path, calculate total duration from contour + fill durations
                if entrance_anim.get('type') == 'follow_svg_path':
                    contour_dur = entrance_anim.get('contour_duration_sec', 2.0)
                    fill_dur = entrance_anim.get('fill_duration_sec', 1.0)
                    entrance_duration = contour_dur + fill_dur
                else:
                    entrance_duration = entrance_anim.get('duration', 0.5)
                    
                entrance_frames = int(entrance_duration * variables.frame_rate)
                entrance_type = entrance_anim.get('type', 'none')
                
                print(f"    ▶️  Entrance animation: {entrance_type} ({entrance_frames} frames, {entrance_duration:.2f}s)")
                
                # Determine if this is a hand-based animation
                hand_based_anims = ['click', 'pinch', 'grasp', 'pull_down', 'shaking_finger', 
                                   'hook', 'hand_heart', 'open_hand', 'hand_gun', 'extend',
                                   'push_diagonal', 'push_horizontally', 'hand_from_bottom', 'hands_from_bottom']
                is_hand_based = is_push_animation or entrance_type in hand_based_anims
                is_follow_path = entrance_type == 'follow_svg_path'
                
                # For follow_svg_path, copy svg_path and preextracted points from layer to entrance_anim
                if is_follow_path and 'svg_path' in layer and 'svg_path' not in entrance_anim:
                    entrance_anim['svg_path'] = layer['svg_path']
                    
                    # Also copy path_config if it was already extracted
                    if 'path_config' in layer:
                        path_cfg = layer['path_config']
                        # Extract points from path_config (it can be a list of points or a dict with 'points' key)
                        if isinstance(path_cfg, list):
                            entrance_anim['_preextracted_points'] = path_cfg
                        elif isinstance(path_cfg, dict) and 'points' in path_cfg:
                            entrance_anim['_preextracted_points'] = path_cfg['points']
                
                # Generate entrance animation frames
                for frame_idx in range(entrance_frames):
                    # Start with current state
                    anim_frame = variables.drawn_frame.copy()
                    
                    # Apply entrance animation to the new layer content
                    if is_push_animation:
                        # Use push animation with hand overlay
                        # Prefer a push-specific hand if it was preloaded into variables
                        if getattr(variables, 'push_hand', None) is not None:
                            print("  ✓ Using push-specific hand for push animation")
                            p_hand = variables.push_hand.copy()
                            p_hand_mask_inv = variables.push_hand_mask_inv.copy()
                            p_hand_ht = variables.push_hand_ht
                            p_hand_wd = variables.push_hand_wd
                        else:
                            print("  → Using default hand for push animation")
                            p_hand = hand.copy()
                            p_hand_mask_inv = hand_mask_inv.copy()
                            p_hand_ht = hand_ht
                            p_hand_wd = hand_wd

                        layer_animated, hand_position = apply_push_animation_with_hand(
                            layer_vars.drawn_frame,
                            entrance_anim,
                            frame_idx,
                            entrance_frames,
                            variables.frame_rate,
                            p_hand,
                            p_hand_mask_inv,
                            p_hand_ht,
                            p_hand_wd
                        )
                        # Store the final hand position for hand exit animation
                        if frame_idx == entrance_frames - 1:
                            variables.last_hand_x, variables.last_hand_y = hand_position
                    elif is_hand_based:
                        # Use hand-based gesture animations
                        layer_animated, hand_position = apply_gesture_entrance_animation(
                            layer_vars.drawn_frame,
                            entrance_anim,
                            frame_idx,
                            entrance_frames,
                            variables.frame_rate,
                            hand,
                            hand_mask_inv,
                            hand_ht,
                            hand_wd,
                            variables.resize_wd,
                            variables.resize_ht
                        )
                        # Store the final hand position for hand exit animation
                        if frame_idx == entrance_frames - 1 and hand_position[0] >= 0:
                            variables.last_hand_x, variables.last_hand_y = hand_position
                    elif is_follow_path:
                        # Use SVG path following animation
                        layer_animated = apply_follow_svg_path_animation(
                            variables.drawn_frame.copy(),
                            layer_img_original,
                            entrance_anim,
                            frame_idx,
                            entrance_frames,
                            variables.frame_rate,
                            variables.resize_wd,
                            variables.resize_ht
                        )
                    else:
                        # Use standard entrance animation
                        layer_animated = apply_entrance_animation(
                            layer_vars.drawn_frame,
                            entrance_anim,
                            frame_idx,
                            entrance_frames,
                            variables.frame_rate
                        )
                    
                    # Blend animated layer with current frame
                    # For entrance animations, layer_animated already contains the properly animated content
                    # with white background where the element hasn't appeared yet, so we composite it directly
                    if opacity < 1.0:
                        # Blend the entire animated frame with opacity
                        anim_frame = cv2.addWeighted(anim_frame, 1 - opacity, layer_animated, opacity, 0).astype(np.uint8)
                    else:
                        # Composite only non-white pixels from the animated layer
                        anim_mask = np.any(layer_animated < 250, axis=2).astype(np.float32)
                        anim_mask_3d = anim_mask[:, :, np.newaxis]
                        anim_frame = np.where(anim_mask_3d > 0, layer_animated, anim_frame).astype(np.uint8)
                    
                    # Apply watermark and write frame
                    if variables.watermark_path:
                        anim_frame = apply_watermark(
                            anim_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(anim_frame)
                    variables.frames_written += 1
                
                # Hand exit animation (disappear downwards) for push animations
                if is_push_animation and getattr(variables, 'last_hand_x', None) is not None:
                    print("  👋 Generating hand exit animation (downwards)")
                    hand_exit_duration = 0.5  # seconds
                    hand_exit_frames = int(hand_exit_duration * variables.frame_rate)
                    
                    # Get the hand that was used
                    if getattr(variables, 'push_hand', None) is not None:
                        p_hand = variables.push_hand
                        p_hand_mask_inv = variables.push_hand_mask_inv
                        p_hand_ht = variables.push_hand_ht
                        p_hand_wd = variables.push_hand_wd
                    else:
                        p_hand = hand
                        p_hand_mask_inv = hand_mask_inv
                        p_hand_ht = hand_ht
                        p_hand_wd = hand_wd

                    # Apply hand scaling if specified (must match the scaling used in apply_push_animation_with_hand)
                    hand_scale = entrance_anim.get('hand_scale', 1.0)
                    if hand_scale != 1.0 and p_hand is not None:
                        new_hand_wd = int(p_hand_wd * hand_scale)
                        new_hand_ht = int(p_hand_ht * hand_scale)
                        if new_hand_wd > 0 and new_hand_ht > 0:
                            p_hand = cv2.resize(p_hand, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
                            p_hand_mask_inv = cv2.resize(p_hand_mask_inv, (new_hand_wd, new_hand_ht), interpolation=cv2.INTER_LANCZOS4)
                            p_hand_wd = new_hand_wd
                            p_hand_ht = new_hand_ht

                    start_hand_x = variables.last_hand_x
                    start_hand_y = variables.last_hand_y
                    
                    # The layer is now fully visible
                    layer_fully_visible = layer_vars.drawn_frame
                    
                    for exit_idx in range(hand_exit_frames):
                        progress = exit_idx / max(hand_exit_frames - 1, 1)
                        # Ease in for exit (accelerate downwards)
                        progress = progress * progress 
                        
                        # Move hand down
                        drop_distance = p_hand_ht * 1.2
                        
                        current_hand_y = start_hand_y + int(drop_distance * progress)
                        current_hand_x = start_hand_x
                        
                        # Start with the background (before layer)
                        anim_frame = variables.drawn_frame.copy()
                        
                        # Composite the fully visible layer
                        if opacity < 1.0:
                             anim_frame = cv2.addWeighted(anim_frame, 1 - opacity, layer_fully_visible, opacity, 0).astype(np.uint8)
                        else:
                             anim_mask = np.any(layer_fully_visible < 250, axis=2).astype(np.float32)
                             anim_mask_3d = np.stack([anim_mask] * 3, axis=2)
                             anim_frame = np.where(anim_mask_3d > 0, layer_fully_visible, anim_frame).astype(np.uint8)
                        
                        # Draw hand at new position
                        if p_hand is not None:
                             anim_frame = draw_hand_on_img(
                                anim_frame, p_hand, current_hand_x, current_hand_y,
                                p_hand_mask_inv, p_hand_ht, p_hand_wd,
                                variables.resize_ht, variables.resize_wd
                            )
                        
                        # Apply watermark and write frame
                        if variables.watermark_path:
                            anim_frame = apply_watermark(
                                anim_frame, variables.watermark_path,
                                variables.watermark_position, variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        variables.video_object.write(anim_frame)
                        variables.frames_written += 1

                # Update drawn_frame with the final state after entrance animation completes
                # This ensures the layer is visible in subsequent frames (final hold)
                anim_frame = variables.drawn_frame.copy()
                if opacity < 1.0:
                    layer_content = layer_vars.drawn_frame * layer_mask_3d
                    old_background = anim_frame * layer_mask_3d
                    blended_layer = cv2.addWeighted(old_background, 1 - opacity, layer_content, opacity, 0)
                    variables.drawn_frame = (layer_mask_3d * blended_layer + 
                                           (1 - layer_mask_3d) * anim_frame).astype(np.uint8)
                else:
                    variables.drawn_frame = np.where(layer_mask_3d > 0, layer_vars.drawn_frame, anim_frame).astype(np.uint8)
            
            # Apply path animation if configured
            if path_anim and path_anim.get('enabled', False):
                path_duration = path_anim.get('duration', 2.0)
                path_frames = int(path_duration * variables.frame_rate)
                orient_to_path = path_anim.get('orient_to_path', False)
                draw_path = path_anim.get('draw_path', False)
                path_color = path_anim.get('path_color', [0, 0, 0])  # BGR
                path_thickness = path_anim.get('path_thickness', 2)
                
                print(f"    🛤️  Path animation: {path_anim.get('type', 'linear')} " +
                      f"({path_frames} frames, orient={orient_to_path}, draw_path={draw_path})")
                
                # Generate path animation frames
                for frame_idx in range(path_frames):
                    # Start with current state
                    anim_frame = variables.drawn_frame.copy()
                    
                    # Optionally draw the path progressively
                    if draw_path:
                        progress = frame_idx / max(path_frames - 1, 1)
                        anim_frame = draw_path_progressive(
                            anim_frame, 
                            path_anim, 
                            progress,
                            tuple(path_color),
                            path_thickness
                        )
                    
                    # Apply path animation to move/rotate the layer
                    layer_on_path = apply_path_animation(
                        layer_vars.drawn_frame,
                        path_anim,
                        frame_idx,
                        path_frames,
                        orient_to_path
                    )
                    
                    # Create mask for path layer content
                    path_layer_mask = np.any(layer_on_path < 250, axis=2).astype(np.float32)
                    path_layer_mask_3d = path_layer_mask[:, :, np.newaxis]
                    
                    # Blend layer on path with current frame
                    if opacity < 1.0:
                        layer_content = layer_on_path * path_layer_mask_3d
                        old_background = anim_frame * path_layer_mask_3d
                        blended_layer = cv2.addWeighted(old_background, 1 - opacity, layer_content, opacity, 0)
                        anim_frame = (path_layer_mask_3d * blended_layer + 
                                     (1 - path_layer_mask_3d) * anim_frame).astype(np.uint8)
                    else:
                        anim_frame = np.where(path_layer_mask_3d > 0, layer_on_path, anim_frame).astype(np.uint8)
                    
                    # Apply watermark and write frame
                    if variables.watermark_path:
                        anim_frame = apply_watermark(
                            anim_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(anim_frame)
                    variables.frames_written += 1
                
                # Update drawn_frame to final position
                variables.drawn_frame = anim_frame.copy()

            # Apply transform animation if configured
            transform_anim = layer.get('transform_animation', None)
            if transform_anim and transform_anim.get('enabled', False):
                trans_duration = transform_anim.get('duration', 2.0)
                trans_frames = int(trans_duration * variables.frame_rate)
                start_delay = transform_anim.get('start_delay', 0.0)
                
                print(f"    🔄 Transform animation: {transform_anim.get('type', 'transform')} " +
                      f"({trans_frames} frames, delay={start_delay}s)")
                
                # Starting position (use layer_content_pos which is correct for all layer types)
                current_pos = layer_content_pos
                
                # Generate the start frame (Background + Layer at initial pos)
                # We use apply_transform_animation with frame_idx=0 to get the correct composition
                # This ensures continuity during the delay phase
                start_frame = apply_transform_animation(
                    background_before_layer.copy(),
                    layer_drawn_region,
                    transform_anim,
                    0, # frame_idx
                    trans_frames,
                    variables.frame_rate,
                    current_pos
                )
                
                # Handle hand exit before transform animation starts
                # If we just finished drawing, the hand is still on screen. We should animate it out.
                if layer_mode == 'draw' and hasattr(layer_vars, 'last_hand_x') and hasattr(layer_vars, 'last_hand_y'):
                    print("    👋 Hand exit animation before transform...")
                    hand_exit_duration = 0.5
                    hand_exit_frames = int(hand_exit_duration * variables.frame_rate)
                    
                    # Use the hand that was used for drawing
                    t_hand = hand
                    t_hand_mask_inv = hand_mask_inv
                    t_hand_ht = hand_ht
                    t_hand_wd = hand_wd
                    
                    start_hand_x = layer_vars.last_hand_x
                    start_hand_y = layer_vars.last_hand_y
                    
                    for exit_idx in range(hand_exit_frames):
                        progress = exit_idx / max(hand_exit_frames - 1, 1)
                        progress = progress * progress # Ease in
                        
                        # Move hand down
                        drop_distance = t_hand_ht * 1.2
                        current_hand_y = start_hand_y + int(drop_distance * progress)
                        current_hand_x = start_hand_x
                        
                        # Use start_frame as base (layer is visible)
                        anim_frame = start_frame.copy()
                        
                        # Draw hand
                        anim_frame = draw_hand_on_img(
                            anim_frame, t_hand, current_hand_x, current_hand_y,
                            t_hand_mask_inv, t_hand_ht, t_hand_wd,
                            variables.resize_ht, variables.resize_wd
                        )
                        
                        if variables.watermark_path:
                            anim_frame = apply_watermark(
                                anim_frame, variables.watermark_path,
                                variables.watermark_position, variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        variables.video_object.write(anim_frame)
                        variables.frames_written += 1
                    
                    # Clear hand position so we don't trigger another exit later
                    if hasattr(variables, 'last_hand_x'):
                        del variables.last_hand_x
                    if hasattr(variables, 'last_hand_y'):
                        del variables.last_hand_y

                # Apply delay if specified
                if start_delay > 0:
                    delay_frames = int(start_delay * variables.frame_rate)
                    for _ in range(delay_frames):
                        frame = start_frame.copy() # Use the frame WITH layer
                        if variables.watermark_path:
                            frame = apply_watermark(
                                frame, variables.watermark_path,
                                variables.watermark_position, variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        variables.video_object.write(frame)
                        variables.frames_written += 1
                
                # Generate transform animation frames
                for frame_idx in range(trans_frames):
                    # Start with clean background (before layer was added)
                    anim_frame = background_before_layer.copy()
                    
                    # Apply transform animation
                    anim_frame = apply_transform_animation(
                        anim_frame,
                        layer_drawn_region,
                        transform_anim,
                        frame_idx,
                        trans_frames,
                        variables.frame_rate,
                        current_pos
                    )
                    
                    # Apply watermark and write frame
                    if variables.watermark_path:
                        anim_frame = apply_watermark(
                            anim_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(anim_frame)
                    variables.frames_written += 1
                
                # Update drawn_frame to final position
                variables.drawn_frame = anim_frame.copy()
                
                # Clear hand position after transform animation to prevent it from appearing again
                if hasattr(variables, 'last_hand_x'):
                    del variables.last_hand_x
                if hasattr(variables, 'last_hand_y'):
                    del variables.last_hand_y
            
            # Apply attention animation (e.g. pointing) if configured
            attention_anim = layer.get('attention_animation', None)
            if attention_anim and attention_anim.get('type') == 'point_at':
                print(f"    👉 Attention animation: point_at ({attention_anim.get('direction', 'left')})")
                
                # Use pointing hand if available, otherwise fallback to default hand
                if getattr(variables, 'pointing_hand', None) is not None:
                    pt_hand = variables.pointing_hand
                    pt_hand_mask_inv = variables.pointing_hand_mask_inv
                    pt_hand_ht = variables.pointing_hand_ht
                    pt_hand_wd = variables.pointing_hand_wd
                else:
                    pt_hand = hand
                    pt_hand_mask_inv = hand_mask_inv
                    pt_hand_ht = hand_ht
                    pt_hand_wd = hand_wd
                
                # Determine content bounding box for pointing
                # For image layers, we know the position (x1, y1, x2, y2)
                if layer_type == 'image' and y2 > y1 and x2 > x1:
                    content_bbox = (x1, y1, x2, y2)
                elif layer_type in ['text', 'shape', 'arrow']:
                    # For text/shape, we need to find the bounding box of non-white pixels
                    gray = cv2.cvtColor(layer_vars.drawn_frame, cv2.COLOR_BGR2GRAY)
                    content_mask = gray < 250
                    if np.any(content_mask):
                        ys, xs = np.where(content_mask)
                        content_bbox = (xs.min(), ys.min(), xs.max(), ys.max())
                    else:
                        content_bbox = None
                else:
                    content_bbox = None
                
                duration = attention_anim.get('duration', 2.0)
                anim_frames = int(duration * variables.frame_rate)
                
                for frame_idx in range(anim_frames):
                    # Start with current state
                    anim_frame = variables.drawn_frame.copy()
                    
                    # Apply pointing animation
                    anim_frame = apply_pointing_animation(
                        anim_frame,
                        attention_anim,
                        frame_idx,
                        anim_frames,
                        variables.frame_rate,
                        pt_hand,
                        pt_hand_mask_inv,
                        pt_hand_ht,
                        pt_hand_wd,
                        content_bbox
                    )
                    
                    # Apply watermark and write frame
                    if variables.watermark_path:
                        anim_frame = apply_watermark(
                            anim_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(anim_frame)
                    variables.frames_written += 1

            if not ((path_anim and path_anim.get('enabled', False)) or (transform_anim and transform_anim.get('enabled', False))):
                # Final blend of layer (only when path/transform animation is NOT used)
                # For text/shape/arrow layers, positioning is done during rendering
                # so we need to composite the full frames, not extract a region
                if layer_type in ['text', 'shape', 'arrow']:
                    # Composite full frames (position is already in the rendered content)
                    # Create mask for non-white pixels (actual content)
                    gray = cv2.cvtColor(layer_vars.drawn_frame, cv2.COLOR_BGR2GRAY)
                    content_mask = gray < 250
                    content_mask_3d = np.stack([content_mask] * 3, axis=2).astype(np.float32)
                    
                    if opacity < 1.0:
                        # Blend with opacity
                        blended = cv2.addWeighted(variables.drawn_frame, 1 - opacity, layer_vars.drawn_frame, opacity, 0)
                        # Only apply blended content where there is actual content
                        variables.drawn_frame = np.where(content_mask_3d > 0, blended, variables.drawn_frame).astype(np.uint8)
                    else:
                        # Replace only where there is content (non-white pixels)
                        variables.drawn_frame = np.where(content_mask_3d > 0, layer_vars.drawn_frame, variables.drawn_frame).astype(np.uint8)
                else:
                    # For image layers, use the positioned region from the drawn layer
                    if y2 > y1 and x2 > x1:
                        # Extract the drawn region that corresponds to the layer position
                        layer_drawn_region = layer_vars.drawn_frame[y1:y2, x1:x2]
                        
                        if opacity < 1.0:
                            # Blend with opacity
                            old_region = variables.drawn_frame[y1:y2, x1:x2]
                            blended = cv2.addWeighted(old_region, 1 - opacity, layer_drawn_region, opacity, 0)
                            variables.drawn_frame[y1:y2, x1:x2] = blended
                        else:
                            # No opacity blending, just overlay where layer has content
                            variables.drawn_frame[y1:y2, x1:x2] = layer_drawn_region
                    else:
                        # Fallback to full frame blending if dimensions are invalid
                        if opacity < 1.0:
                            layer_content = layer_vars.drawn_frame * layer_mask_3d
                            old_background = variables.drawn_frame * layer_mask_3d
                            blended_layer = cv2.addWeighted(old_background, 1 - opacity, layer_content, opacity, 0)
                            variables.drawn_frame = (layer_mask_3d * blended_layer + 
                                                    (1 - layer_mask_3d) * variables.drawn_frame).astype(np.uint8)
                        else:
                            variables.drawn_frame = np.where(layer_mask_3d > 0, 
                                                            layer_vars.drawn_frame, 
                                                            variables.drawn_frame).astype(np.uint8)
            
            # Propagate last hand position from layer_vars to variables
            # This ensures that hand position updated in draw_text_handwriting (called with layer_vars)
            # is available for the exit animation (which uses variables)
            # However, skip this if a transform animation was executed, as the hand already exited
            transform_anim = layer.get('transform_animation', None)
            has_transform = transform_anim and transform_anim.get('enabled', False)
            
            if not has_transform and hasattr(layer_vars, 'last_hand_x') and hasattr(layer_vars, 'last_hand_y'):
                variables.last_hand_x = layer_vars.last_hand_x
                variables.last_hand_y = layer_vars.last_hand_y
            
            # Hand exit animation
            # Check for explicit hand exit animation config
            hand_exit_config = layer.get('hand_exit_animation', None)
            
            # Determine if we should show hand exit
            # 1. Explicitly configured (and not disabled)
            # 2. OR it's the last layer and we have a hand position (default behavior: slide_down)
            is_last_layer = (layer_idx == len(sorted_layers) - 1)
            should_show_exit = False
            
            if hand_exit_config:
                should_show_exit = hand_exit_config.get('type') != 'none'
            elif is_last_layer and (layer_mode == 'draw' or is_push_animation):
                should_show_exit = True
                # Default config for last layer if not specified
                hand_exit_config = {'type': 'slide_down', 'duration': 0.67, 'easing': 'ease_in'}
            
            # Override: if transform animation occurred, the hand is already gone, so no exit animation
            if has_transform:
                should_show_exit = False

            if should_show_exit and hand_exit_config:
                exit_type = hand_exit_config.get('type', 'slide_down')
                exit_duration = hand_exit_config.get('duration', 0.67)
                exit_easing = hand_exit_config.get('easing', 'ease_in')
                
                hand_exit_frames = int(exit_duration * variables.frame_rate)
                
                # Get start position
                if hasattr(variables, 'last_hand_x') and hasattr(variables, 'last_hand_y'):
                    hand_start_x = variables.last_hand_x
                    hand_start_y = variables.last_hand_y
                    print(f"    👋 Hand exit animation: {exit_type} from ({hand_start_x}, {hand_start_y}) ({hand_exit_frames} frames)")
                else:
                    # Fallback
                    hand_start_x = variables.resize_wd // 2 - hand_wd // 2
                    hand_start_y = variables.resize_ht - hand_ht - 50
                    print(f"    👋 Hand exit animation: {exit_type} from fallback ({hand_start_x}, {hand_start_y}) [no stored position]")

                # Calculate target position based on type
                target_x, target_y = hand_start_x, hand_start_y
                
                if exit_type == 'slide_down':
                    target_y = variables.resize_ht
                elif exit_type == 'slide_up':
                    target_y = -hand_ht
                elif exit_type == 'slide_left':
                    target_x = -hand_wd
                elif exit_type == 'slide_right':
                    target_x = variables.resize_wd
                
                for frame_idx in range(hand_exit_frames):
                    progress = frame_idx / max(1, hand_exit_frames - 1)
                    
                    # Apply easing
                    if exit_easing == 'ease_in':
                        eased_progress = progress * progress
                    elif exit_easing == 'ease_out':
                        eased_progress = 1 - (1 - progress) * (1 - progress)
                    elif exit_easing == 'ease_in_out':
                        if progress < 0.5:
                            eased_progress = 2 * progress * progress
                        else:
                            eased_progress = 1 - (-2 * progress + 2)**2 / 2
                    else: # linear
                        eased_progress = progress
                    
                    # Interpolate position
                    hand_x = int(hand_start_x + (target_x - hand_start_x) * eased_progress)
                    hand_y = int(hand_start_y + (target_y - hand_start_y) * eased_progress)
                    
                    # Create frame with hand
                    exit_frame = variables.drawn_frame.copy()
                    exit_frame = draw_hand_on_img(
                        exit_frame,
                        hand,
                        hand_x,
                        hand_y,
                        hand_mask_inv,
                        hand_ht,
                        hand_wd,
                        variables.resize_ht,
                        variables.resize_wd
                    )
                    
                    # Apply watermark
                    if variables.watermark_path:
                        exit_frame = apply_watermark(
                            exit_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    
                    variables.video_object.write(exit_frame)
                    variables.frames_written += 1
            
            # Apply exit animation after layer is complete (if this is the last layer or configured)
            if exit_anim and exit_anim.get('type') != 'none':
                exit_duration = exit_anim.get('duration', 0.5)
                exit_frames = int(exit_duration * variables.frame_rate)
                print(f"    ◀️  Exit animation: {exit_anim.get('type')} ({exit_frames} frames)")
                
                # Generate exit animation frames
                for frame_idx in range(exit_frames):
                    exit_frame = apply_exit_animation(
                        variables.drawn_frame,
                        exit_anim,
                        frame_idx,
                        exit_frames,
                        variables.frame_rate
                    )
                    
                    if variables.watermark_path:
                        exit_frame = apply_watermark(
                            exit_frame, variables.watermark_path,
                            variables.watermark_position, variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(exit_frame)
                    variables.frames_written += 1
                
                # After exit animation, restore canvas to state before this layer
                # This removes only this layer while keeping all previous layers
                # Layers without exit animations persist on the scene
                variables.drawn_frame = canvas_before_layer.copy()
            # Apply camera transformation if specified
            camera_config = layer.get('camera', None)
            if camera_config:
                # Get parallax depth for this layer (default 1.0 = foreground, no parallax)
                parallax_depth = layer.get('parallax_depth', 1.0)
                print(f"    📷 Applying camera: zoom={camera_config.get('zoom', 1.0)}, parallax_depth={parallax_depth}")
                
                variables.drawn_frame = apply_camera_transform(
                    variables.drawn_frame,
                    camera_config,
                    variables.resize_wd,
                    variables.resize_ht,
                    parallax_depth=parallax_depth
                )
            
            # Apply post-animation effects if specified
            animation_config = layer.get('animation', None)
            if animation_config:
                effect_type = animation_config.get('type', 'none')
                if effect_type != 'none':
                    print(f"    🎬 Applying animation effect: {effect_type}")
                    # Create temporary frames for effect
                    temp_frames = [variables.drawn_frame.copy()]
                    effect_frames = apply_post_animation_effect(
                        temp_frames,
                        animation_config,
                        variables.frame_rate,
                        variables.resize_wd,
                        variables.resize_ht
                    )
                    
                    # Write additional effect frames
                    for effect_frame in effect_frames[1:]:  # Skip first frame (already written)
                        if variables.watermark_path:
                            effect_frame = apply_watermark(
                                effect_frame,
                                variables.watermark_path,
                                variables.watermark_position,
                                variables.watermark_opacity,
                                variables.watermark_scale
                            )
                        variables.video_object.write(effect_frame)
                        variables.frames_written += 1
                    
                    # Update drawn_frame to last effect frame
                    if len(effect_frames) > 0:
                        variables.drawn_frame = effect_frames[-1].copy()
            
            # Apply particle effects if specified
            particle_config = layer.get('particle_effect', None)
            if particle_config and PARTICLE_SYSTEM_AVAILABLE:
                effect_type = particle_config.get('type', 'confetti')
                duration = particle_config.get('duration', 2.0)
                particle_frames = int(duration * variables.frame_rate)
                
                print(f"    ✨ Applying particle effect: {effect_type} ({particle_frames} frames)")
                
                # Generate particle effect frames
                for frame_idx in range(particle_frames):
                    particle_frame = apply_particle_effect(
                        variables.drawn_frame.copy(),
                        particle_config,
                        frame_idx,
                        particle_frames,
                        variables.frame_rate
                    )
                    
                    if variables.watermark_path:
                        particle_frame = apply_watermark(
                            particle_frame,
                            variables.watermark_path,
                            variables.watermark_position,
                            variables.watermark_opacity,
                            variables.watermark_scale
                        )
                    variables.video_object.write(particle_frame)
                    variables.frames_written += 1
            
            # Enregistrer les infos de la couche pour l'export JSON
            if variables.export_json:
                variables.animation_data["layer_info"].append({
                    "layer_index": layer_idx,
                    "image_path": layer.get('image_path', ''),
                    "position": position,
                    "z_index": layer.get('z_index', 0),
                    "scale": layer_scale,
                    "opacity": opacity,
                    "skip_rate": layer_skip_rate,
                    "source_width": source_width,
                    "source_height": source_height,
                    "scale_x": scale_x,
                    "scale_y": scale_y
                })
            
        except Exception as e:
            print(f"    ❌ Erreur lors du dessin de la couche: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Check if there are camera sequences defined at slide level
    camera_sequence = slide_config.get('cameras', None) if slide_config else None
    
    if camera_sequence and len(camera_sequence) > 0:
        # Advanced camera system: multiple cameras with transitions
        print(f"  🎥 Processing camera sequence with {len(camera_sequence)} camera(s)")
        camera_frames = generate_camera_sequence_frames(
            variables.drawn_frame.copy(),
            camera_sequence,
            variables.frame_rate,
            variables.resize_wd,
            variables.resize_ht
        )
        
        # Write all camera sequence frames
        for camera_frame in camera_frames:
            if variables.watermark_path:
                camera_frame = apply_watermark(
                    camera_frame,
                    variables.watermark_path,
                    variables.watermark_position,
                    variables.watermark_opacity,
                    variables.watermark_scale
                )
            variables.video_object.write(camera_frame)
            variables.frames_written += 1
        
        camera_duration = len(camera_frames) / variables.frame_rate
        print(f"  ⏱️ Camera sequence: {camera_duration:.2f}s ({len(camera_frames)} frames)")
    else:
        # Standard final hold behavior
        # Calculate total frames needed for the specified duration
        total_frames_needed = int(variables.frame_rate * variables.end_gray_img_duration_in_sec)
        animation_frames = variables.frames_written
        
        # Calculate animation frames excluding exit animations for proper duration accounting
        # Exit animations are already included in frames_written, but they should be counted
        # as part of the slide duration budget, not cause a warning
        animation_frames_without_exit = animation_frames - total_exit_frames
        
        remaining_frames = max(0, total_frames_needed - animation_frames)
        
        # Display timing information
        animation_duration = animation_frames / variables.frame_rate
        animation_duration_without_exit = animation_frames_without_exit / variables.frame_rate
        exit_animation_duration = total_exit_frames / variables.frame_rate if total_exit_frames > 0 else 0
        final_hold_duration = remaining_frames / variables.frame_rate
        total_duration = (animation_frames + remaining_frames) / variables.frame_rate
        
        print(f"  ⏱️ Animation: {animation_duration_without_exit:.2f}s ({animation_frames_without_exit} frames)")
        if total_exit_frames > 0:
            print(f"  ⏱️ Exit animations: {exit_animation_duration:.2f}s ({total_exit_frames} frames)")
        print(f"  ⏱️ Final hold: {final_hold_duration:.2f}s ({remaining_frames} frames)")
        print(f"  ⏱️ Total duration: {total_duration:.2f}s")
        
        # Only warn if the actual drawing animation (without exit) exceeds the budget
        # Exit animations are intentional and part of the design, not an overrun
        if animation_frames_without_exit > total_frames_needed:
            print(f"  ⚠️ Warning: Animation duration ({animation_duration_without_exit:.2f}s) exceeds specified duration ({variables.end_gray_img_duration_in_sec}s)")
        
        for i in range(remaining_frames):
            # Final hold frames should NOT contain the hand
            # variables.drawn_frame should only contain the drawn content without hand overlay
            # The hand is only added to temporary frames (drawn_frame_with_hand) during animation
            final_frame = variables.drawn_frame.copy()
            # Appliquer le watermark sur l'image finale uniquement
            if variables.watermark_path:
                final_frame = apply_watermark(
                    final_frame,
                    variables.watermark_path,
                    variables.watermark_position,
                    variables.watermark_opacity,
                    variables.watermark_scale
                )
            variables.video_object.write(final_frame)
            variables.frames_written += 1
    
    end_time = time.time()
    print(f"  ⏱️ Temps de dessin des couches: {end_time - start_time:.2f} secondes")
    
    # Display cache statistics if available
    if CACHE_AVAILABLE:
        cache = get_cache()
        cache.print_stats()
    
    # Display multithreading statistics if available
    if MULTITHREAD_AVAILABLE:
        engine = get_engine()
        engine.print_stats()
    
    # Fermer l'objet vidéo
    variables.video_object.release()
    
def export_animation_json(variables, json_path):
    """Exporte les données d'animation au format JSON."""
    if not variables.animation_data:
        print("⚠️ Aucune donnée d'animation à exporter.")
        return False
    
    try:
        # Convert numpy types to Python native types
        def convert_to_native(obj):
            """Convertit les types numpy en types Python natifs."""
            if isinstance(obj, (np.integer, np.int8, np.int16, np.int32, np.int64,
                               np.uint8, np.uint16, np.uint32, np.uint64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float16, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_to_native(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_native(item) for item in obj]
            else:
                return obj
        
        export_data = {
            "metadata": {
                "frame_rate": int(variables.frame_rate),
                "width": int(variables.resize_wd),
                "height": int(variables.resize_ht),
                "split_len": int(variables.split_len),
                "object_skip_rate": int(variables.object_skip_rate),
                "total_frames": len(variables.animation_data["frames_written"]),
                "hand_dimensions": {
                    "width": int(variables.hand_wd),
                    "height": int(variables.hand_ht)
                }
            },
            "animation": convert_to_native(variables.animation_data)
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Données d'animation exportées: {json_path}")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'export JSON: {e}")
        return False


def find_nearest_res(given):
    """Trouve la résolution standard la plus proche pour une dimension donnée."""
    arr = np.array([360, 480, 640, 720, 1080, 1280, 1440, 1920, 2160, 2560, 3840, 4320, 7680])
    idx = (np.abs(arr - given)).argmin()
    return arr[idx]


def calculate_aspect_ratio_dimensions(original_width, original_height, aspect_ratio):
    """Calculate dimensions for a specific aspect ratio.
    
    Args:
        original_width: Original image width
        original_height: Original image height
        aspect_ratio: Target aspect ratio string ('1:1', '16:9', '9:16', 'original')
    
    Returns:
        tuple: (width, height) for the target aspect ratio
    """
    if aspect_ratio == 'original':
        return original_width, original_height
    
    # Parse aspect ratio
    if aspect_ratio == '1:1':
        ratio_w, ratio_h = 1, 1
    elif aspect_ratio == '16:9':
        ratio_w, ratio_h = 16, 9
    elif aspect_ratio == '9:16':
        ratio_w, ratio_h = 9, 16
    else:
        return original_width, original_height
    
    # Calculate dimensions maintaining the aspect ratio
    target_ratio = ratio_w / ratio_h
    original_ratio = original_width / original_height
    
    # Determine base dimension (use the larger dimension as reference)
    if aspect_ratio == '1:1':
        # For 1:1, use the smaller dimension to avoid too much cropping
        base = min(original_width, original_height)
        width = height = find_nearest_res(base)
    elif aspect_ratio == '16:9':
        # HD 16:9 resolutions
        if original_height >= 1080:
            width, height = 1920, 1080
        elif original_height >= 720:
            width, height = 1280, 720
        else:
            height = find_nearest_res(original_height)
            width = find_nearest_res(int(height * target_ratio))
    elif aspect_ratio == '9:16':
        # Vertical video resolutions
        if original_width >= 1080:
            width, height = 1080, 1920
        elif original_width >= 720:
            width, height = 720, 1280
        else:
            width = find_nearest_res(original_width)
            height = find_nearest_res(int(width / target_ratio))
    else:
        width, height = original_width, original_height
    
    return width, height


def apply_aspect_ratio_padding(image, target_width, target_height):
    """Apply padding to maintain aspect ratio with letterboxing/pillarboxing.
    
    Args:
        image: Input image (numpy array)
        target_width: Target width
        target_height: Target height
    
    Returns:
        Padded image with white background
    """
    img_height, img_width = image.shape[:2]
    
    # Calculate scaling to fit within target dimensions
    scale = min(target_width / img_width, target_height / img_height)
    new_width = int(img_width * scale)
    new_height = int(img_height * scale)
    
    # Resize image
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
    
    # Create white canvas
    canvas = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255
    
    # Calculate position to center the image
    x_offset = (target_width - new_width) // 2
    y_offset = (target_height - new_height) // 2
    
    # Place image on canvas
    canvas[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
    
    return canvas


def apply_watermark(frame, watermark_path, position='bottom-right', opacity=0.5, scale=0.1):
    """Apply watermark to a frame.
    
    Args:
        frame: Input frame (numpy array)
        watermark_path: Path to watermark image
        position: Position string ('top-left', 'top-right', 'bottom-left', 'bottom-right', 'center')
        opacity: Watermark opacity (0.0 to 1.0)
        scale: Scale of watermark relative to frame width (0.0 to 1.0)
    
    Returns:
        Frame with watermark applied
    """
    if not watermark_path or not os.path.exists(watermark_path):
        return frame
    
    try:
        # Load watermark
        watermark = cv2.imread(watermark_path, cv2.IMREAD_UNCHANGED)
        if watermark is None:
            print(f"⚠️ Warning: Could not load watermark from {watermark_path}")
            return frame
        
        # Calculate watermark size
        frame_height, frame_width = frame.shape[:2]
        watermark_width = int(frame_width * scale)
        watermark_height = int(watermark.shape[0] * (watermark_width / watermark.shape[1]))
        watermark_resized = cv2.resize(watermark, (watermark_width, watermark_height), interpolation=cv2.INTER_LANCZOS4)
        
        # Handle alpha channel
        if watermark_resized.shape[2] == 4:
            # Has alpha channel
            watermark_bgr = watermark_resized[:, :, :3]
            watermark_alpha = watermark_resized[:, :, 3] / 255.0 * opacity
        else:
            # No alpha channel, use opacity
            watermark_bgr = watermark_resized
            watermark_alpha = np.ones((watermark_height, watermark_width)) * opacity
        
        # Calculate position
        margin = 20
        if position == 'top-left':
            y1, y2 = margin, margin + watermark_height
            x1, x2 = margin, margin + watermark_width
        elif position == 'top-right':
            y1, y2 = margin, margin + watermark_height
            x1, x2 = frame_width - watermark_width - margin, frame_width - margin
        elif position == 'bottom-left':
            y1, y2 = frame_height - watermark_height - margin, frame_height - margin
            x1, x2 = margin, margin + watermark_width
        elif position == 'bottom-right':
            y1, y2 = frame_height - watermark_height - margin, frame_height - margin
            x1, x2 = frame_width - watermark_width - margin, frame_width - margin
        elif position == 'center':
            y1, y2 = (frame_height - watermark_height) // 2, (frame_height + watermark_height) // 2
            x1, x2 = (frame_width - watermark_width) // 2, (frame_width + watermark_width) // 2
        else:
            # Default to bottom-right
            y1, y2 = frame_height - watermark_height - margin, frame_height - margin
            x1, x2 = frame_width - watermark_width - margin, frame_width - margin
        
        # Ensure bounds are within frame
        y1, y2 = max(0, y1), min(frame_height, y2)
        x1, x2 = max(0, x1), min(frame_width, x2)
        
        # Adjust watermark size if it doesn't fit
        actual_height = y2 - y1
        actual_width = x2 - x1
        if actual_height != watermark_height or actual_width != watermark_width:
            watermark_bgr = watermark_bgr[:actual_height, :actual_width]
            watermark_alpha = watermark_alpha[:actual_height, :actual_width]
        
        # Apply watermark using alpha blending
        roi = frame[y1:y2, x1:x2]
        for c in range(3):
            roi[:, :, c] = roi[:, :, c] * (1 - watermark_alpha) + watermark_bgr[:, :, c] * watermark_alpha
        
        frame[y1:y2, x1:x2] = roi
        
    except Exception as e:
        print(f"⚠️ Warning: Error applying watermark: {e}")
    
    return frame


def process_layer_morphing(scene_config, morph_config, verbose=False):
    """
    Process layer morphing based on configuration.
    
    Args:
        scene_config: Scene configuration dictionary
        morph_config: Morphing configuration dictionary
        verbose: Whether to print verbose output
    
    Returns:
        List of morphed frames
    """
    if not LAYER_MORPHING_AVAILABLE:
        if verbose:
            print("⚠️ Layer morphing module not available")
        return []
    
    layers = scene_config.get('layers', [])
    if not layers:
        return []
    
    # Get morphing parameters
    morph_type = morph_config.get('type', 'crossfade')
    frames_per_transition = morph_config.get('frames_per_transition', 30)
    hold_duration = morph_config.get('hold_duration', 15)
    consecutive_layers = morph_config.get('consecutive_layers', True)
    layer_pairs = morph_config.get('layer_pairs', [])
    
    if verbose:
        print(f"🔄 Processing layer morphing:")
        print(f"  Type: {morph_type}")
        print(f"  Frames per transition: {frames_per_transition}")
        print(f"  Hold duration: {hold_duration}")
    
    # For now, return empty - actual implementation would require
    # rendering layers to images first
    morphed_frames = []
    
    if verbose:
        print(f"  ℹ️  Layer morphing setup complete")
    
    return morphed_frames


class AllVariables:
    """Classe conteneur pour toutes les variables et paramètres du processus."""
    def __init__(
        self,
        frame_rate=None,
        resize_wd=None,
        resize_ht=None,
        split_len=None,
        object_skip_rate=None,
        bg_object_skip_rate=None,
        end_gray_img_duration_in_sec=None,
        export_json=False,
        watermark_path=None,
        watermark_position='bottom-right',
        watermark_opacity=0.5,
        watermark_scale=0.1,
        enable_audio=True,
        fast_mode=False,
    ):
        self.frame_rate = frame_rate
        self.resize_wd = resize_wd
        self.resize_ht = resize_ht
        self.split_len = split_len
        self.object_skip_rate = object_skip_rate
        self.bg_object_skip_rate = bg_object_skip_rate
        self.end_gray_img_duration_in_sec = end_gray_img_duration_in_sec
        self.export_json = export_json
        self.watermark_path = watermark_path
        self.watermark_position = watermark_position
        self.watermark_opacity = watermark_opacity
        self.watermark_scale = watermark_scale
        self.enable_audio = enable_audio
        self.fast_mode = fast_mode
        
        # Variables qui seront ajoutées plus tard
        self.img_ht = None
        self.img_wd = None
        self.img_gray = None
        self.img_thresh = None
        self.img = None
        self.hand_ht = None
        self.hand_wd = None
        self.hand = None
        self.hand_mask = None
        self.hand_mask_inv = None
        self.video_object = None
        self.drawn_frame = None
        
        # Variables pour l'export JSON
        self.animation_data = None
        
        
        # Push-specific hand variables (optional, used when push_hand images are available)
        self.push_hand = None
        self.push_hand_mask = None
        self.push_hand_mask_inv = None
        self.push_hand_ht = 0
        self.push_hand_wd = 0
        
        # Frame counter for tracking total frames written
        self.frames_written = 0
        
        # CACHING: Frame duplicate detection
        self.prev_frame_hash = None
        self.cached_frame_with_hand = None
        self.duplicate_frames_skipped = 0
        
        # OPTIMIZATION: Reusable buffers to avoid repeated memory allocation
        self.temp_frame_buffer = None  # Reused for frame operations
        self.temp_mask_buffer = None   # Reused for mask operations
        self.gray_conversion_cache = {}  # Cache for BGR->GRAY conversions


def write_frame_smart(variables, frame_with_hand):
    """
    Intelligently write a frame to video, skipping duplicates.
    
    Uses hash-based comparison to detect if the current frame is identical
    to the previous one. If it is, reuses the cached frame instead of
    recomputing hand overlay + watermark.
    
    Args:
        variables: AllVariables object
        frame_with_hand: Frame with hand overlay applied
    
    Returns:
        bool: True if frame was written, False if skipped as duplicate
    """
    # Compute hash of the base drawn_frame (before hand/watermark)
    frame_hash = hashlib.md5(variables.drawn_frame.tobytes()).hexdigest()
    
    # Check if this is a duplicate of the previous frame
    if frame_hash == variables.prev_frame_hash and variables.cached_frame_with_hand is not None:
        # Frame is identical to previous, reuse cached version
        variables.video_object.write(variables.cached_frame_with_hand)
        variables.frames_written += 1
        variables.duplicate_frames_skipped += 1
        return False  # Skipped (used cache)
    else:
        # Frame is different, write normally
        variables.video_object.write(frame_with_hand)
        variables.frames_written += 1
        
        # Update cache (no need to copy, frame_with_hand is already a copy)
        variables.prev_frame_hash = frame_hash
        variables.cached_frame_with_hand = frame_with_hand
        return True  # Written fresh



# Global mask cache with LRU eviction
_MASK_CACHE = {}
_MASK_CACHE_ORDER = []
_MASK_CACHE_MAX_SIZE = 64  # Store up to 64 masks in cache


def get_content_mask(image, threshold=250):
    """
    Get content mask with intelligent caching.
    
    Computes np.any(image < threshold, axis=2) with caching to avoid
    redundant calculations for the same image regions.
    
    Args:
        image: Input image (numpy array)
        threshold: Pixel intensity threshold (default: 250)
    
    Returns:
        numpy array: Boolean mask of content pixels
    """
    global _MASK_CACHE, _MASK_CACHE_ORDER
    
    # Compute hash of the image for cache key
    # Use a subset of the image for faster hashing on large images
    h, w = image.shape[:2]
    sample_step = max(1, min(h, w) // 32)  # Sample every Nth pixel
    sample = image[::sample_step, ::sample_step]
    image_hash = hashlib.md5(sample.tobytes()).hexdigest()
    
    cache_key = (image_hash, threshold, image.shape)
    
    # Check cache
    if cache_key in _MASK_CACHE:
        # Cache hit! Move to end (most recently used)
        _MASK_CACHE_ORDER.remove(cache_key)
        _MASK_CACHE_ORDER.append(cache_key)
        return _MASK_CACHE[cache_key]
    
    # Cache miss - compute mask
    result = np.any(image < threshold, axis=2)
    
    # Store in cache
    _MASK_CACHE[cache_key] = result
    _MASK_CACHE_ORDER.append(cache_key)
    
    # Evict oldest if cache is full
    if len(_MASK_CACHE) > _MASK_CACHE_MAX_SIZE:
        oldest_key = _MASK_CACHE_ORDER.pop(0)
        del _MASK_CACHE[oldest_key]
    
    return result




def get_gray_cached(variables, image):
    """
    Get grayscale version of image with caching to avoid repeated conversions.
    
    Args:
        variables: AllVariables object (for cache access)
        image: Input BGR image
    
    Returns:
        Grayscale version of image
    """
    # Compute hash for cache key (sample for speed)
    h, w = image.shape[:2]
    sample_step = max(1, min(h, w) // 32)
    sample = image[::sample_step, ::sample_step]
    img_hash = hashlib.md5(sample.tobytes()).hexdigest()
    
    # Check cache
    if img_hash in variables.gray_conversion_cache:
        return variables.gray_conversion_cache[img_hash]
    
    # Convert and cache
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variables.gray_conversion_cache[img_hash] = gray
    
    # LRU eviction if cache too large
    if len(variables.gray_conversion_cache) > 32:
        # Remove oldest (first added)
        oldest_key = next(iter(variables.gray_conversion_cache))
        del variables.gray_conversion_cache[oldest_key]
    
    return gray


# ============================================================
# LAYER OUTPUT CACHING SYSTEM (Phase 3)
# ============================================================

# Cache directory
_LAYER_CACHE_DIR = ".griboo_cache"

def _ensure_cache_dir():
    """Create cache directory if it doesn't exist."""
    os.makedirs(_LAYER_CACHE_DIR, exist_ok=True)


def _compute_layer_hash(image_path, layer_config):
    """
    Compute unique hash for a layer based on image content and configuration.
    
    Args:
        image_path: Path to the layer image
        layer_config: Dictionary of layer configuration (entrance animations, effects, etc.)
    
    Returns:
        str: MD5 hash representing this layer's unique state
    """
    hash_components = []
    
    # 1. Image content hash
    if os.path.exists(image_path):
        with open(image_path, 'rb') as f:
            image_hash = hashlib.md5(f.read()).hexdigest()
        hash_components.append(image_hash)
    else:
        hash_components.append("no_image")
    
    # 2. Configuration hash (sorted for consistency)
    config_str = json.dumps(layer_config, sort_keys=True)
    config_hash = hashlib.md5(config_str.encode()).hexdigest()
    hash_components.append(config_hash)
    
    # Combine all components
    combined = "_".join(hash_components)
    return hashlib.md5(combined.encode()).hexdigest()


def save_layer_to_cache(layer_hash, frames_data, metadata):
    """
    Save rendered layer frames to cache.
    
    Args:
        layer_hash: Unique hash for this layer
        frames_data: List of numpy arrays (video frames)
        metadata: Dict with frame_count, dimensions, etc.
    """
    _ensure_cache_dir()
    
    cache_file = os.path.join(_LAYER_CACHE_DIR, f"{layer_hash}.npz")
    
    # Save frames as compressed numpy archive
    np.savez_compressed(
        cache_file,
        frames=np.array(frames_data),
        metadata=json.dumps(metadata)
    )
    
    print(f"  💾 Layer cached: {cache_file}")


def load_layer_from_cache(layer_hash):
    """
    Load rendered layer frames from cache.
    
    Args:
        layer_hash: Unique hash for this layer
    
    Returns:
        tuple: (frames_list, metadata_dict) or (None, None) if not found
    """
    cache_file = os.path.join(_LAYER_CACHE_DIR, f"{layer_hash}.npz")
    
    if not os.path.exists(cache_file):
        return None, None
    
    try:
        data = np.load(cache_file, allow_pickle=True)
        frames = list(data['frames'])
        metadata = json.loads(str(data['metadata']))
        
        print(f"  ⚡ Layer loaded from cache: {len(frames)} frames")
        return frames, metadata
    except Exception as e:
        print(f"  ⚠️  Cache load failed: {e}")
        return None, None



def common_divisors(num1, num2):
    """Trouve tous les diviseurs communs de deux nombres et les renvoie triés."""
    common_divs = []
    min_num = min(num1, num2)
    
    for i in range(1, min_num + 1):
        if num1 % i == 0 and num2 % i == 0:
            common_divs.append(i)
    return common_divs


def compose_layers(layers_config, target_width, target_height, base_path="."):
    """Compose plusieurs couches d'images en une seule image.
    
    Args:
        layers_config: Liste de configurations de couches avec:
            - image_path: chemin vers l'image
            - position: dict avec x, y
            - anchor_point: point d'ancrage de la position (optionnel, défaut 'top-left')
                           'top-left': position est le coin supérieur gauche (comportement par défaut)
                           'center': position est le centre de l'objet
            - width: largeur explicite pour redimensionner (optionnel, priorité sur scale)
            - height: hauteur explicite pour redimensionner (optionnel, priorité sur scale)
            - z_index: ordre de superposition
            - scale: échelle de l'image (optionnel, défaut 1.0)
            - opacity: opacité de la couche (optionnel, défaut 1.0)
            - intelligent_eraser: si True, efface la zone de collision avant de dessiner (optionnel, défaut False)
        target_width: largeur du canvas cible
        target_height: hauteur du canvas cible
        base_path: chemin de base pour résoudre les chemins relatifs
    
    Returns:
        Image composée (numpy array BGR)
    """
    # Créer un canvas blanc
    canvas = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255
    
    # Trier les couches par z_index (du plus petit au plus grand)
    sorted_layers = sorted(layers_config, key=lambda x: x.get('z_index', 0))
    
    print(f"  📐 Composition de {len(sorted_layers)} couche(s)...")
    
    for layer in sorted_layers:
        try:
            # Check if this is a text layer
            layer_type = layer.get('type', 'image')
            
            if layer_type == 'text':
                # Render text to image
                text_config = layer.get('text_config', {})
                if not text_config or 'text' not in text_config:
                    print(f"    ⚠️ Configuration de texte manquante ou invalide")
                    continue
                
                # Backward compatibility: if layer.position is not set but text_config.position is,
                # use text_config.position as layer.position
                if 'position' not in layer and 'position' in text_config:
                    layer['position'] = text_config['position']
                
                # Display text config details for verification
                config_display = format_text_config_for_display(text_config)
                print(f"    📝 Génération de texte pour composition {config_display}")
                # For layer-based rendering with anchor_point, use layer position
                # Otherwise, use text_config.position if available, else position at (0,0)
                text_config_for_render = text_config.copy()
                anchor_point = layer.get('anchor_point', None)  # None means no anchor_point specified
                layer_position = layer.get('position', None)
                
                if anchor_point == 'center' and layer_position:
                    # For center anchor, use the layer position directly in text rendering
                    text_config_for_render['position'] = layer_position
                    text_config_for_render['anchor_point'] = 'center'
                elif 'position' in text_config:
                    # Use text_config.position (backward compatibility)
                    # Don't override it
                    pass
                else:
                    # No position specified, default to (0,0)
                    text_config_for_render['position'] = {'x': 0, 'y': 0}
                
                layer_img = render_text_to_image(
                    text_config_for_render,
                    target_width,
                    target_height
                )
            elif layer_type == 'shape':
                # Render shape to image
                shape_config = layer.get('shape_config', {})
                if not shape_config or 'shape' not in shape_config:
                    print(f"    ⚠️ Configuration de forme manquante ou invalide")
                    continue
                
                shape_type = shape_config.get('shape', 'circle')
                print(f"    🔷 Génération de forme pour composition: {shape_type}")
                
                # For center anchor, pass through the layer position to shape rendering
                shape_config_for_render = shape_config.copy()
                anchor_point = layer.get('anchor_point', 'top-left')
                layer_position = layer.get('position', {'x': target_width // 2, 'y': target_height // 2})
                
                if anchor_point == 'center':
                    # Use layer position for shape center
                    shape_config_for_render['position'] = layer_position
                # else shape_config already has its position
                
                # For polygon shapes, temporarily add points from path_config for rendering
                if shape_type == 'polygon' and 'path_config' in layer:
                    shape_config_for_render['points'] = layer['path_config']
                
                layer_img = render_shape_to_image(
                    shape_config_for_render,
                    target_width,
                    target_height
                )
            elif layer_type == 'arrow':
                # Render arrow fully drawn (for composition, no animation)
                arrow_config = layer.get('arrow_config', {})
                if not arrow_config or 'start' not in arrow_config or 'end' not in arrow_config:
                    print(f"    ⚠️ Configuration de flèche manquante ou invalide")
                    continue
                
                print(f"    ➡️  Génération de flèche pour composition")
                # Create white canvas and draw fully completed arrow
                layer_img = np.ones((target_height, target_width, 3), dtype=np.uint8) * 255
                layer_img = draw_arrow_progressive(
                    layer_img,
                    arrow_config,
                    1.0,  # Fully drawn
                    target_width,
                    target_height
                )
            elif layer_type == 'kivg':
                # Handle kivg layer type (SVG animation using kivg plugin)
                # For static composition, render the SVG as a final image
                svg_path = layer.get('svg_path', '')
                if not svg_path:
                    print(f"    ⚠️ Configuration kivg manquante: svg_path requis")
                    continue
                # Resolve svg path: sanitize and handle both local and URL paths
                svg_temp_file = None
                if isinstance(svg_path, str):
                    svg_path = svg_path.strip().strip('"').strip("'")
                try:
                    from path_extractor import is_url, handle_file_or_url
                except Exception:
                    is_url = None
                    handle_file_or_url = None
                if is_url and isinstance(svg_path, str) and is_url(svg_path):
                    try:
                        svg_local_path, is_temp = handle_file_or_url(svg_path)
                        if is_temp:
                            svg_temp_file = svg_local_path
                        svg_path = svg_local_path
                    except Exception as e:
                        print(f"    ⚠️ Erreur lors du téléchargement SVG: {e}")
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                        continue
                else:
                    # Not a URL - handle as file path
                    if isinstance(svg_path, str) and not os.path.isabs(svg_path):
                        svg_path = os.path.join(base_path, svg_path)
                if not os.path.exists(svg_path):
                    print(f"    ⚠️ Fichier SVG introuvable: {svg_path}")
                    # Cleanup temp file if any
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
                    continue
                print(f"    🎨 Génération de couche kivg pour composition: {os.path.basename(svg_path)}")
                # Render SVG as a static image using cairosvg
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                        tmp_path = tmp_file.name
                        cairosvg.svg2png(url=svg_path, write_to=tmp_path, 
                                       output_width=target_width, 
                                       output_height=target_height)
                    layer_img = cv2.imread(tmp_path)
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
                    if layer_img is None:
                        print(f"    ⚠️ Impossible de lire l'image SVG convertie: {svg_path}")
                        # Cleanup temp file if any (done in finally)
                        continue
                except Exception as e:
                    print(f"    ⚠️ Erreur lors de la conversion SVG: {e}")
                    # Cleanup temp file if any
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
                    continue
                finally:
                    # Cleanup downloaded SVG temp file if present
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
            else:
                # Résoudre et charger l'image de la couche (URL ou chemin local)
                image_path = layer.get('image_path', '')
                
                # Résoudre chemin local si ce n'est pas une URL
                if not (image_path.startswith('http://') or image_path.startswith('https://')):
                    if not os.path.isabs(image_path):
                        image_path = os.path.join(base_path, image_path)
                
                # Charger l'image avec support URLs
                layer_img = load_image_from_url_or_path(image_path)
                if layer_img is None:
                    continue
            
            # Appliquer le redimensionnement explicite (width/height) ou l'échelle
            # width/height prend la priorité sur scale pour la compatibilité avec les éditeurs externes
            explicit_width = layer.get('width', None)
            explicit_height = layer.get('height', None)
            scale = layer.get('scale', 1.0)  # Get scale for logging
            
            if explicit_width is not None and explicit_height is not None:
                # Redimensionnement explicite demandé
                new_width = int(explicit_width)
                new_height = int(explicit_height)
                layer_img = cv2.resize(layer_img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            elif scale != 1.0:
                # Utiliser scale si pas de width/height explicite
                new_width = int(layer_img.shape[1] * scale)
                new_height = int(layer_img.shape[0] * scale)
                layer_img = cv2.resize(layer_img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            
            # Calculer les dimensions finales de la couche
            layer_h, layer_w = layer_img.shape[:2]
            
            # Obtenir la position et le point d'ancrage
            position_raw = layer.get('position', {'x': 0, 'y': 0})
            # Normalize position to handle string values like "center"
            position = normalize_position(position_raw, target_width, target_height)
            anchor_point = layer.get('anchor_point', 'top-left')  # 'top-left' ou 'center'
            
            # For text/shape/arrow layers that render to full canvas, they handle positioning internally
            # so we always use (0,0) for layer placement
            if layer_type in ['text', 'shape', 'arrow']:
                x = 0
                y = 0
            else:
                x = int(position.get('x', 0))  # Convertir en entier
                y = int(position.get('y', 0))  # Convertir en entier
                
                # Ajuster la position selon le point d'ancrage pour les images
                if anchor_point == 'center':
                    # Si le point d'ancrage est le centre, ajuster pour obtenir le coin supérieur gauche
                    x = x - layer_w // 2
                    y = y - layer_h // 2
            
            # Obtenir l'opacité
            opacity = layer.get('opacity', 1.0)
            opacity = max(0.0, min(1.0, opacity))  # Limiter entre 0 et 1
            
            # S'assurer que la couche reste dans les limites du canvas
            x1 = max(0, x)
            y1 = max(0, y)
            x2 = min(target_width, x + layer_w)
            y2 = min(target_height, y + layer_h)
            
            # Calculer les coordonnées correspondantes dans l'image de la couche
            lx1 = max(0, -x)
            ly1 = max(0, -y)
            lx2 = lx1 + (x2 - x1)
            ly2 = ly1 + (y2 - y1)
            
            # Vérifier qu'il y a une région valide à copier
            if x2 <= x1 or y2 <= y1 or lx2 <= lx1 or ly2 <= ly1:
                print(f"    ⚠️ Couche hors limites: {os.path.basename(image_path)}")
                continue
            
            # Copier la région de la couche sur le canvas avec opacité
            layer_region = layer_img[ly1:ly2, lx1:lx2]
            canvas_region = canvas[y1:y2, x1:x2].copy()
            
            # Intelligent eraser: efface la zone de collision avant de dessiner
            intelligent_eraser = layer.get('intelligent_eraser', False)
            if intelligent_eraser:
                # Créer un masque de contenu (pixels non-blancs) de la nouvelle couche
                # Un pixel est considéré comme du contenu s'il est significativement différent du blanc
                threshold = 250
                layer_content_mask = np.any(layer_region < threshold, axis=2)
                
                # Effacer (mettre en blanc) les zones du canvas où la nouvelle couche a du contenu
                canvas_region[layer_content_mask] = [255, 255, 255]
            
            if opacity < 1.0:
                # Mélanger avec opacité
                canvas[y1:y2, x1:x2] = cv2.addWeighted(
                    canvas_region, 1 - opacity, layer_region, opacity, 0
                )
            else:
                # Pour opacité 1.0, copier seulement les pixels non-blancs de la couche
                # Cela préserve le fond blanc et l'effet d'effacement
                threshold = 250
                layer_content_mask = np.any(layer_region < threshold, axis=2)
                canvas_region[layer_content_mask] = layer_region[layer_content_mask]
                canvas[y1:y2, x1:x2] = canvas_region
            
            z_idx = layer.get('z_index', 0)
            eraser_str = ", eraser:on" if intelligent_eraser else ""
            
            # Get layer description for logging
            if layer_type == 'text':
                layer_desc = f"text:{text_config.get('text', '')[:30]}..."
            elif layer_type == 'shape':
                layer_desc = f"shape:{shape_config.get('shape', 'unknown')}"
            elif layer_type == 'arrow':
                layer_desc = "arrow"
            else:
                layer_desc = os.path.basename(image_path)
            
            print(f"    ✓ Couche appliquée: {layer_desc} " + 
                  f"(z:{z_idx}, pos:{x},{y}, scale:{scale:.2f}, opacity:{opacity:.2f}{eraser_str})")
        
        except Exception as e:
            print(f"    ❌ Erreur lors de l'application de la couche: {e}")
            continue
    
    return canvas


def compose_scene_with_camera(scene_config, camera_config=None, scene_width=1920, scene_height=1080, 
                               background='#FFFFFF', base_path=".", verbose=True):
    """Compose a scene with camera-based viewport positioning.
    
    Similar to the TypeScript exportSceneImage function, this renders a scene
    with all layers positioned correctly relative to the camera viewport.
    
    Args:
        scene_config: Scene configuration dict with:
            - layers: List of layer configurations
            - backgroundImage: Optional background image path
            - sceneCameras: Optional list of camera configurations (first default camera will be used)
        camera_config: Optional camera configuration dict with:
            - width: Camera viewport width (default: 800)
            - height: Camera viewport height (default: 450)
            - position: Dict with x, y (0.0-1.0, default 0.5, 0.5 for center)
            - isDefault: Boolean indicating if this is the default camera
        scene_width: Scene width in pixels (default: 1920)
        scene_height: Scene height in pixels (default: 1080)
        background: Background color (hex string or RGB tuple, default: '#FFFFFF')
        base_path: Base path for resolving relative file paths
    
    Returns:
        Composed image as numpy array (BGR format)
    """
    # Get camera configuration
    if camera_config is None:
        # Try to get default camera from scene_config
        scene_cameras = scene_config.get('sceneCameras', [])
        if scene_cameras:
            # Find default camera
            for cam in scene_cameras:
                if cam.get('isDefault', False):
                    camera_config = cam
                    break
            # If no default found, use first camera
            if camera_config is None and scene_cameras:
                camera_config = scene_cameras[0]
    
    # Set default camera values if no camera config
    if camera_config is None:
        camera_config = {
            'width': 800,
            'height': 450,
            'position': {'x': 0.5, 'y': 0.5},
            'zoom': 1.0
        }
    
    # Use camera dimensions for canvas (output size)
    canvas_width = int(camera_config.get('width', 800))
    canvas_height = int(camera_config.get('height', 450))
    
    # Get zoom factor
    zoom = camera_config.get('zoom', 1.0)
    if zoom <= 0:
        zoom = 1.0
    
    # Calculate viewport size in scene coordinates based on zoom
    # When zoom > 1.0, viewport is smaller (zooming in)
    # When zoom < 1.0, viewport is larger (zooming out)
    viewport_width = canvas_width / zoom
    viewport_height = canvas_height / zoom
    
    # Parse background color
    if isinstance(background, str):
        if background.startswith('#'):
            # Convert hex to BGR
            rgb = tuple(int(background[i:i+2], 16) for i in (1, 3, 5))
            bg_color = (rgb[2], rgb[1], rgb[0])  # Convert RGB to BGR
        else:
            bg_color = (255, 255, 255)  # Default white
    elif isinstance(background, (list, tuple)) and len(background) == 3:
        # Assume RGB, convert to BGR
        bg_color = (background[2], background[1], background[0])
    else:
        bg_color = (255, 255, 255)
    
    # Create canvas with background color
    canvas = np.full((canvas_height, canvas_width, 3), bg_color, dtype=np.uint8)
    
    # Calculate camera viewport in scene coordinates
    camera_pos_raw = camera_config.get('position', {'x': 0.5, 'y': 0.5})
    
    # Normalize camera position to dict format (handle both list [x, y] and dict {'x': x, 'y': y})
    if isinstance(camera_pos_raw, list):
        if len(camera_pos_raw) >= 2:
            camera_pos = {'x': camera_pos_raw[0], 'y': camera_pos_raw[1]}
        else:
            camera_pos = {'x': 0.5, 'y': 0.5}  # Default to center if list is invalid
    else:
        camera_pos = camera_pos_raw
    
    # Camera position is the center of the viewport in scene coordinates
    camera_center_x = camera_pos['x'] * scene_width
    camera_center_y = camera_pos['y'] * scene_height
    # Calculate top-left corner of viewport
    camera_x = camera_center_x - (viewport_width / 2)
    camera_y = camera_center_y - (viewport_height / 2)
    
    if verbose: print(f"  📷 Camera: output={canvas_width}x{canvas_height}, zoom={zoom:.2f}, viewport={viewport_width:.1f}x{viewport_height:.1f} at scene position ({camera_x:.1f}, {camera_y:.1f})")
    
    # Render scene background image if exists
    background_image = scene_config.get('backgroundImage', None)
    if background_image:
        try:
            # Load background image
            if background_image.startswith('http://') or background_image.startswith('https://'):
                bg_img = load_image_from_url_or_path(background_image)
            else:
                if not os.path.isabs(background_image):
                    background_image = os.path.join(base_path, background_image)
                bg_img = load_image_from_url_or_path(background_image)
            
            if bg_img is not None:
                # Calculate source rectangle (portion of background to show)
                # Use viewport dimensions (accounting for zoom) not canvas dimensions
                bg_h, bg_w = bg_img.shape[:2]
                source_x = int((camera_x / scene_width) * bg_w)
                source_y = int((camera_y / scene_height) * bg_h)
                source_width = int((viewport_width / scene_width) * bg_w)
                source_height = int((viewport_height / scene_height) * bg_h)
                
                # Clamp to image bounds
                source_x = max(0, min(source_x, bg_w - 1))
                source_y = max(0, min(source_y, bg_h - 1))
                source_width = min(source_width, bg_w - source_x)
                source_height = min(source_height, bg_h - source_y)
                
                # Extract and resize the cropped portion
                if source_width > 0 and source_height > 0:
                    cropped_bg = bg_img[source_y:source_y+source_height, source_x:source_x+source_width]
                    canvas = cv2.resize(cropped_bg, (canvas_width, canvas_height), interpolation=cv2.INTER_LINEAR)
                    if verbose: print(f"  🖼️  Background image rendered with camera cropping")
        except Exception as e:
            if verbose: print(f"  ⚠️ Failed to render background image: {e}")
    
    # Get and sort layers by z_index
    layers = scene_config.get('layers', [])
    sorted_layers = sorted(layers, key=lambda x: x.get('z_index', 0))
    
    if verbose: print(f"  📐 Composing {len(sorted_layers)} layer(s) with camera positioning...")
    
    # Render each layer
    for layer in sorted_layers:
        try:
            # Check layer visibility
            if not layer.get('visible', True):
                continue
            
            layer_type = layer.get('type', 'image')
            
            # Render layer to image based on type
            layer_img = None
            
            if layer_type == 'text':
                text_config = layer.get('text_config', {})
                if not text_config or 'text' not in text_config:
                    continue
                # Display text config details for verification
                if verbose:
                    config_display = format_text_config_for_display(text_config)
                    text_content = text_config.get('text', '')[:MAX_TEXT_DISPLAY_LENGTH]
                    print(f"    📝 Rendering text layer: \"{text_content}...\" {config_display}")
                # Pass layer position and anchor_point to text rendering if not already in text_config
                text_config_for_render = text_config.copy()
                # Only apply zoom transformations if zoom != 1.0
                if zoom != 1.0:
                    if 'position' not in text_config_for_render:
                        layer_position = layer.get('position', None)
                        if layer_position:
                            # Scale position by zoom to match the zoomed scene canvas
                            text_config_for_render['position'] = {
                                'x': int(layer_position.get('x', 0) * zoom),
                                'y': int(layer_position.get('y', 0) * zoom)
                            }
                    # Scale font size by zoom to render crisp text instead of scaling later
                    if 'size' in text_config_for_render and text_config_for_render['size'] > 0:
                        text_config_for_render['size'] = int(text_config_for_render['size'] * zoom)
                else:
                    # No zoom, just pass position without scaling
                    if 'position' not in text_config_for_render:
                        layer_position = layer.get('position', None)
                        if layer_position:
                            text_config_for_render['position'] = layer_position
                if 'anchor_point' not in text_config_for_render:
                    text_config_for_render['anchor_point'] = layer.get('anchor_point', 'top-left')
                # Render text to zoomed scene size to avoid blurry scaling
                zoomed_scene_width = int(scene_width * zoom) if zoom != 1.0 else scene_width
                zoomed_scene_height = int(scene_height * zoom) if zoom != 1.0 else scene_height
                layer_img = render_text_to_image(text_config_for_render, zoomed_scene_width, zoomed_scene_height)
                
            elif layer_type == 'shape':
                shape_config = layer.get('shape_config', {})
                if not shape_config:
                    continue
                # For polygon shapes, temporarily add points from path_config for rendering
                render_config = shape_config.copy()
                shape_type = shape_config.get('shape', 'circle')
                if shape_type == 'polygon' and 'path_config' in layer:
                    render_config['points'] = layer['path_config']
                # Render shape to full scene size
                layer_img = render_shape_to_image(render_config, scene_width, scene_height)
                
            elif layer_type == 'arrow':
                arrow_config = layer.get('arrow_config', {})
                if not arrow_config or 'start' not in arrow_config or 'end' not in arrow_config:
                    continue
                # Render arrow fully drawn
                layer_img = np.ones((scene_height, scene_width, 3), dtype=np.uint8) * 255
                layer_img = draw_arrow_progressive(layer_img, arrow_config, 1.0, scene_width, scene_height)
                
            elif layer_type == 'whiteboard':
                # For whiteboard/strokes, we need to render strokes
                strokes = layer.get('strokes', [])
                if not strokes:
                    continue
                # Create white canvas and render strokes
                layer_img = np.ones((scene_height, scene_width, 3), dtype=np.uint8) * 255
                # Render each stroke
                for stroke in strokes:
                    points = stroke.get('points', [])
                    if len(points) < 2:
                        continue
                    stroke_width = stroke.get('strokeWidth', stroke.get('stroke_width', 2))
                    stroke_color_str = stroke.get('strokeColor', stroke.get('stroke_color', '#000000'))
                    # Parse stroke color
                    if isinstance(stroke_color_str, str) and stroke_color_str.startswith('#'):
                        rgb = tuple(int(stroke_color_str[i:i+2], 16) for i in (1, 3, 5))
                        stroke_color = (rgb[2], rgb[1], rgb[0])  # RGB to BGR
                    else:
                        stroke_color = (0, 0, 0)
                    
                    # Draw stroke path
                    if len(points) == 2:
                        pt1 = (int(points[0]['x']), int(points[0]['y']))
                        pt2 = (int(points[1]['x']), int(points[1]['y']))
                        cv2.line(layer_img, pt1, pt2, stroke_color, int(stroke_width), cv2.LINE_AA)
                    else:
                        # Use quadratic curves for smooth strokes
                        for i in range(len(points) - 1):
                            pt1 = (int(points[i]['x']), int(points[i]['y']))
                            pt2 = (int(points[i+1]['x']), int(points[i+1]['y']))
                            cv2.line(layer_img, pt1, pt2, stroke_color, int(stroke_width), cv2.LINE_AA)
                
            elif layer_type == 'kivg':
                # Handle kivg layer type (SVG animation using kivg plugin)
                # For static composition, render the SVG as a final image
                svg_path = layer.get('svg_path', '')
                if not svg_path:
                    print(f"    ⚠️ Configuration kivg manquante: svg_path requis")
                    continue
                # Resolve svg path: sanitize and handle both local and URL paths
                svg_temp_file = None
                if isinstance(svg_path, str):
                    svg_path = svg_path.strip().strip('"').strip("'")
                try:
                    from path_extractor import is_url, handle_file_or_url
                except Exception:
                    is_url = None
                    handle_file_or_url = None
                if is_url and isinstance(svg_path, str) and is_url(svg_path):
                    try:
                        svg_local_path, is_temp = handle_file_or_url(svg_path)
                        if is_temp:
                            svg_temp_file = svg_local_path
                        svg_path = svg_local_path
                    except Exception as e:
                        print(f"    ⚠️ Erreur lors du téléchargement SVG: {e}")
                        if svg_temp_file and os.path.exists(svg_temp_file):
                            try:
                                os.unlink(svg_temp_file)
                            except OSError:
                                pass
                        continue
                else:
                    # Not a URL - handle as file path
                    if isinstance(svg_path, str) and not os.path.isabs(svg_path):
                        svg_path = os.path.join(base_path, svg_path)
                if not os.path.exists(svg_path):
                    print(f"    ⚠️ Fichier SVG introuvable: {svg_path}")
                    continue
                    # Cleanup temp file if any
                    if svg_temp_file and os.path.exists(svg_temp_file):
                        try:
                            os.unlink(svg_temp_file)
                        except OSError:
                            pass
                # Render SVG as a static image using cairosvg
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                        tmp_path = tmp_file.name
                        cairosvg.svg2png(url=svg_path, write_to=tmp_path, 
                                       output_width=scene_width, 
                                       output_height=scene_height)
                    layer_img = cv2.imread(tmp_path)
                    os.unlink(tmp_path)
                    if layer_img is None:
                        print(f"    ⚠️ Impossible de lire l'image SVG convertie: {svg_path}")
                        continue
                except Exception as e:
                    print(f"    ⚠️ Erreur lors de la conversion SVG: {e}")
                    continue
                
            else:
                # Image layer
                image_path = layer.get('image_path', '')
                if not image_path:
                    continue
                # Resolve path
                if not (image_path.startswith('http://') or image_path.startswith('https://')):
                    if not os.path.isabs(image_path):
                        image_path = os.path.join(base_path, image_path)
                layer_img = load_image_from_url_or_path(image_path)
                if layer_img is None:
                    continue
            
            # Apply explicit resizing (width/height) or scale
            # width/height takes priority over scale for compatibility with external editors
            explicit_width = layer.get('width', None)
            explicit_height = layer.get('height', None)
            
            if explicit_width is not None and explicit_height is not None and layer_img is not None:
                # Explicit resizing requested
                new_width = int(explicit_width)
                new_height = int(explicit_height)
                layer_img = cv2.resize(layer_img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            else:
                # Use scale if no explicit width/height
                scale = layer.get('scale', 1.0)
                if scale != 1.0 and layer_img is not None:
                    new_width = int(layer_img.shape[1] * scale)
                    new_height = int(layer_img.shape[0] * scale)
                    layer_img = cv2.resize(layer_img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            
            # Get final layer dimensions
            layer_h, layer_w = layer_img.shape[:2] if layer_img is not None else (0, 0)
            
            # Get layer position (in scene coordinates) and anchor point
            # For text/shape/arrow layers that render to full scene, positioning is handled internally
            # so layer position is always (0, 0)
            if layer_type in ['text', 'shape', 'arrow', 'whiteboard']:
                layer_x = 0
                layer_y = 0
            else:
                position_raw = layer.get('position', {'x': 0, 'y': 0})
                
                # Normalize position to dict format (handle string, list, and dict formats)
                position = normalize_position(position_raw, scene_width, scene_height)
                
                anchor_point = layer.get('anchor_point', 'top-left')  # 'top-left' or 'center'
                
                layer_x = position.get('x', 0)
                layer_y = position.get('y', 0)
                
                # Adjust position based on anchor point
                if anchor_point == 'center':
                    # If anchor point is center, adjust to get top-left corner
                    layer_x = layer_x - layer_w // 2
                    layer_y = layer_y - layer_h // 2
            
            # Calculate layer position relative to camera viewport (in scene coordinates)
            # For text/shape/arrow layers that render to full scene and handle positioning internally,
            # we need to account for the camera viewport cropping
            if layer_type in ['text', 'shape', 'arrow', 'whiteboard']:
                # These layers are rendered to full scene size, so we crop them based on camera viewport
                relative_x = -camera_x
                relative_y = -camera_y
            else:
                relative_x = layer_x - camera_x
                relative_y = layer_y - camera_y
            
            # Apply zoom scaling to convert from scene coordinates to canvas coordinates
            # When zoom > 1, scene content appears larger in canvas (zoomed in)
            # When zoom < 1, scene content appears smaller in canvas (zoomed out)
            relative_x = relative_x * zoom
            relative_y = relative_y * zoom
            
            # Scale layer dimensions for zoom
            # Skip for text layers as they're already rendered at zoomed size
            if zoom != 1.0 and layer_img is not None and layer_type != 'text':
                scaled_w = int(layer_w * zoom)
                scaled_h = int(layer_h * zoom)
                if scaled_w > 0 and scaled_h > 0:
                    layer_img = cv2.resize(layer_img, (scaled_w, scaled_h), interpolation=cv2.INTER_LINEAR)
                    layer_w, layer_h = scaled_w, scaled_h
            
            # Get rotation and flip
            rotation = layer.get('rotation', 0)
            flip_x = layer.get('flipX', False)
            flip_y = layer.get('flipY', False)
            
            # Check if this layer uses path_template (transformations already applied)
            uses_path_template = layer.get('path_template', None) is not None
            
            # Apply transformations if needed (skip if already applied via path_template)
            if (rotation != 0 or flip_x or flip_y) and not uses_path_template:
                # Get image dimensions
                layer_h, layer_w = layer_img.shape[:2]
                
                # Apply flip
                if flip_x:
                    layer_img = cv2.flip(layer_img, 1)  # Horizontal flip
                if flip_y:
                    layer_img = cv2.flip(layer_img, 0)  # Vertical flip
                
                # Apply rotation
                if rotation != 0:
                    # Get rotation matrix (rotate around center)
                    center = (layer_w / 2, layer_h / 2)
                    rotation_matrix = cv2.getRotationMatrix2D(center, rotation, 1.0)
                    # Calculate new bounding box
                    cos = np.abs(rotation_matrix[0, 0])
                    sin = np.abs(rotation_matrix[0, 1])
                    new_w = int((layer_h * sin) + (layer_w * cos))
                    new_h = int((layer_h * cos) + (layer_w * sin))
                    # Adjust rotation matrix for new size
                    rotation_matrix[0, 2] += (new_w / 2) - center[0]
                    rotation_matrix[1, 2] += (new_h / 2) - center[1]
                    # Apply rotation with white background
                    layer_img = cv2.warpAffine(layer_img, rotation_matrix, (new_w, new_h), 
                                               borderMode=cv2.BORDER_CONSTANT, 
                                               borderValue=(255, 255, 255))
                    # Adjust position to account for size change
                    relative_x -= (new_w - layer_w) / 2
                    relative_y -= (new_h - layer_h) / 2
            
            # Get opacity
            opacity = layer.get('opacity', 1.0)
            opacity = max(0.0, min(1.0, opacity))
            
            # Calculate region to copy
            layer_h, layer_w = layer_img.shape[:2]
            
            # Calculate intersection with canvas
            x1_canvas = max(0, int(relative_x))
            y1_canvas = max(0, int(relative_y))
            x2_canvas = min(canvas_width, int(relative_x + layer_w))
            y2_canvas = min(canvas_height, int(relative_y + layer_h))
            
            # Calculate corresponding region in layer image
            x1_layer = max(0, int(-relative_x))
            y1_layer = max(0, int(-relative_y))
            x2_layer = x1_layer + (x2_canvas - x1_canvas)
            y2_layer = y1_layer + (y2_canvas - y1_canvas)
            
            # Check if there's a valid region to copy
            if x2_canvas <= x1_canvas or y2_canvas <= y1_canvas:
                continue
            
            # Extract regions
            layer_region = layer_img[y1_layer:y2_layer, x1_layer:x2_layer]
            canvas_region = canvas[y1_canvas:y2_canvas, x1_canvas:x2_canvas].copy()
            
            # Blend with opacity
            if opacity < 1.0:
                canvas[y1_canvas:y2_canvas, x1_canvas:x2_canvas] = cv2.addWeighted(
                    canvas_region, 1 - opacity, layer_region, opacity, 0
                )
            else:
                # For opacity 1.0, copy only non-white pixels (preserve transparency)
                threshold = 250
                layer_content_mask = np.any(layer_region < threshold, axis=2)
                canvas_region[layer_content_mask] = layer_region[layer_content_mask]
                canvas[y1_canvas:y2_canvas, x1_canvas:x2_canvas] = canvas_region
            
            # Log layer
            z_idx = layer.get('z_index', 0)
            layer_id = layer.get('id', 'unknown')
            layer_scale = layer.get('scale', 1.0)
            if verbose: print(f"    ✓ Layer applied: {layer_type} (id:{layer_id}, z:{z_idx}, " +
                  f"scene_pos:({layer_x:.1f},{layer_y:.1f}), " +
                  f"canvas_pos:({relative_x:.1f},{relative_y:.1f}), " +
                  f"scale:{layer_scale:.2f}, zoom:{zoom:.2f}, opacity:{opacity:.2f})")
            
        except Exception as e:
            if verbose: print(f"    ❌ Error rendering layer: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    return canvas


def export_scene_to_video(scene_config, output_path, fps=30, duration=None, 
                          camera_config=None, scene_width=1920, scene_height=1080,
                          background='#FFFFFF', base_path=".", crf=18,
                          camera_animation=None):
    """Export a scene to video with camera-based viewport positioning.
    
    This function uses the compose_scene_with_camera logic to render each frame
    of the video, properly placing all elements relative to the camera viewport.
    
    Args:
        scene_config: Scene configuration dict with:
            - layers: List of layer configurations
            - backgroundImage: Optional background image path
            - sceneCameras: Optional list of camera configurations
            - duration: Optional scene duration in seconds (overrides duration parameter)
        output_path: Path to save the output video file
        fps: Frames per second (default: 30)
        duration: Video duration in seconds (default: 5.0, or from scene_config)
        camera_config: Optional camera configuration dict (if None, uses sceneCameras)
        scene_width: Scene width in pixels (default: 1920)
        scene_height: Scene height in pixels (default: 1080)
        background: Background color (default: '#FFFFFF')
        base_path: Base path for resolving relative file paths
        crf: Video quality (0-51, lower = better, 18 is visually lossless)
        camera_animation: Optional dict with camera animation config:
            - type: 'pan', 'zoom', 'static' (default: 'static')
            - start_position: Starting camera position {'x', 'y'}
            - end_position: Ending camera position {'x', 'y'}
            - start_zoom: Starting zoom level (for zoom animation)
            - end_zoom: Ending zoom level (for zoom animation)
            - easing: 'linear', 'ease_in', 'ease_out', 'ease_in_out'
    
    Returns:
        dict: Status information with 'success' boolean and 'output_path' string
    """
    print("\n" + "="*60)
    print("🎬 SCENE VIDEO EXPORT")
    print("="*60)
    
    # Determine duration
    if duration is None:
        # Check if duration is specified in scene config
        if 'duration' in scene_config:
            duration = scene_config['duration']
        else:
            # Calculate duration dynamically from layer durations
            layers = scene_config.get('layers', [])
            if layers:
                total_duration = 0.0
                for layer in layers:
                    # Get layer duration (draw_duration, duration, or default)
                    layer_duration = layer.get('draw_duration', layer.get('duration', 2.0))
                    total_duration += layer_duration
                duration = total_duration if total_duration > 0 else 5.0
                print(f"  ⏱️  Calculated duration from {len(layers)} layer(s): {duration:.2f}s")
            else:
                duration = 5.0  # Default if no layers
    
    # Calculate total frames
    total_frames = int(duration * fps)
    
    print(f"  📹 Output: {output_path}")
    print(f"  ⏱️  Duration: {duration}s ({total_frames} frames @ {fps} fps)")
    
    # Get camera configuration
    if camera_config is None:
        scene_cameras = scene_config.get('sceneCameras', [])
        if scene_cameras:
            for cam in scene_cameras:
                if cam.get('isDefault', False):
                    camera_config = cam
                    break
            if camera_config is None and scene_cameras:
                camera_config = scene_cameras[0]
    
    # Set default camera if still None
    if camera_config is None:
        camera_config = {
            'width': scene_width,
            'height': scene_height,
            'position': {'x': 0.5, 'y': 0.5}
        }
    
    # Get camera dimensions
    camera_width = int(camera_config.get('width', scene_width))
    camera_height = int(camera_config.get('height', scene_height))
    
    print(f"  📷 Camera: {camera_width}x{camera_height}")
    
    # Initialize video writer
    try:
        # Determine video codec
        if output_path.endswith('.avi'):
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        else:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        
        video_writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (camera_width, camera_height)
        )
        
        if not video_writer.isOpened():
            raise Exception("Failed to open video writer")
        
        print(f"  ✓ Video writer initialized")
        
    except Exception as e:
        print(f"  ❌ Failed to initialize video writer: {e}")
        return {'success': False, 'error': str(e)}
    
    # Helper function for easing
    def apply_easing(t, easing='linear'):
        """Apply easing function to normalized time t (0.0 to 1.0)."""
        if easing == 'ease_in':
            return t * t
        elif easing == 'ease_out':
            return 1 - (1 - t) * (1 - t)
        elif easing == 'ease_in_out':
            if t < 0.5:
                return 2 * t * t
            else:
                return 1 - 2 * (1 - t) * (1 - t)
        else:  # linear
            return t
    
    # Render frames
    try:
        print(f"  🎨 Rendering {total_frames} frames...")
        
        for frame_idx in range(total_frames):
            # Calculate progress (0.0 to 1.0)
            progress = frame_idx / max(1, total_frames - 1) if total_frames > 1 else 0.0
            
            # Calculate current camera configuration based on animation
            current_camera = camera_config.copy()
            
            if camera_animation:
                anim_type = camera_animation.get('type', 'static')
                easing = camera_animation.get('easing', 'linear')
                eased_progress = apply_easing(progress, easing)
                
                if anim_type == 'pan':
                    # Pan camera from start to end position
                    start_pos = camera_animation.get('start_position', {'x': 0.5, 'y': 0.5})
                    end_pos = camera_animation.get('end_position', {'x': 0.5, 'y': 0.5})
                    
                    current_x = start_pos['x'] + (end_pos['x'] - start_pos['x']) * eased_progress
                    current_y = start_pos['y'] + (end_pos['y'] - start_pos['y']) * eased_progress
                    
                    current_camera['position'] = {'x': current_x, 'y': current_y}
                
                elif anim_type == 'zoom':
                    # Zoom camera
                    start_zoom = camera_animation.get('start_zoom', 1.0)
                    end_zoom = camera_animation.get('end_zoom', 2.0)
                    
                    current_zoom = start_zoom + (end_zoom - start_zoom) * eased_progress
                    
                    # Adjust camera size based on zoom
                    base_width = camera_animation.get('base_width', camera_width)
                    base_height = camera_animation.get('base_height', camera_height)
                    
                    current_camera['width'] = int(base_width / current_zoom)
                    current_camera['height'] = int(base_height / current_zoom)
            
            # Compose frame using the camera positioning logic (verbose=False for performance)
            frame = compose_scene_with_camera(
                scene_config,
                current_camera,
                scene_width,
                scene_height,
                background,
                base_path,
                verbose=False  # Disable per-frame logging for performance
            )
            
            # Ensure frame dimensions match camera dimensions
            if frame.shape[:2] != (camera_height, camera_width):
                frame = cv2.resize(frame, (camera_width, camera_height), interpolation=cv2.INTER_LANCZOS4)
            
            # Write frame
            video_writer.write(frame)
            
            # Progress indicator
            if (frame_idx + 1) % max(1, total_frames // 10) == 0:
                percent = int((frame_idx + 1) / total_frames * 100)
                print(f"    Progress: {percent}% ({frame_idx + 1}/{total_frames} frames)")
        
        print(f"  ✓ All frames rendered")
        
    except Exception as e:
        print(f"  ❌ Error rendering frames: {e}")
        import traceback
        traceback.print_exc()
        video_writer.release()
        return {'success': False, 'error': str(e)}
    
    finally:
        video_writer.release()
    
    # Convert to H.264 if requested
    if crf is not None and crf != 18:
        temp_path = output_path.replace('.mp4', '_temp.mp4')
        os.rename(output_path, temp_path)
        
        try:
            print(f"  🔄 Converting to H.264 (CRF={crf})...")
            ffmpeg_convert(temp_path, output_path, crf=crf)
            os.remove(temp_path)
            print(f"  ✓ Conversion complete")
        except Exception as e:
            print(f"  ⚠️ Conversion failed: {e}")
            os.rename(temp_path, output_path)
    
    print(f"\n✅ Video export complete: {output_path}")
    print("="*60)
    
    return {
        'success': True,
        'output_path': output_path,
        'duration': duration,
        'fps': fps,
        'frames': total_frames,
        'resolution': f"{camera_width}x{camera_height}"
    }


def export_scene_to_whiteboard_video(scene_config, output_path, fps=30,
                                     camera_config=None, scene_width=1920, scene_height=1080,
                                     background='#FFFFFF', base_path=".", crf=18,
                                     draw_speed=8, show_hand=True, hand_path=None, 
                                     final_hold_duration=2.0):
    """Export a scene to video with whiteboard-style progressive drawing animation.
    
    This function animates layers progressively with a drawing hand that follows
    the content being drawn, creating a whiteboard/doodly-style animation.
    
    Args:
        scene_config: Scene configuration dict with:
            - layers: List of layer configurations (must have z_index for draw order)
            - backgroundImage: Optional background image path
            - sceneCameras: Optional list of camera configurations
        output_path: Path to save the output video file
        fps: Frames per second (default: 30)
        camera_config: Optional camera configuration dict
        scene_width: Scene width in pixels (default: 1920)
        scene_height: Scene height in pixels (default: 1080)
        background: Background color (default: '#FFFFFF')
        base_path: Base path for resolving relative file paths
        crf: Video quality (0-51, lower = better, 18 is visually lossless)
        draw_speed: Drawing speed factor (lower = slower, default: 8)
        show_hand: Whether to show the drawing hand (default: True)
        hand_path: Path to drawing hand image (default: uses built-in)
        final_hold_duration: Duration to hold final frame in seconds (default: 2.0)
    
    Returns:
        dict: Status information with 'success' boolean and details
    """
    print("\n" + "="*60)
    print("🎬 WHITEBOARD VIDEO EXPORT")
    print("="*60)
    
    # Get camera configuration
    if camera_config is None:
        scene_cameras = scene_config.get('sceneCameras', [])
        if scene_cameras:
            for cam in scene_cameras:
                if cam.get('isDefault', False):
                    camera_config = cam
                    break
            if camera_config is None and scene_cameras:
                camera_config = scene_cameras[0]
    
    if camera_config is None:
        camera_config = {
            'width': scene_width,
            'height': scene_height,
            'position': {'x': 0.5, 'y': 0.5}
        }
    
    camera_width = int(camera_config.get('width', scene_width))
    camera_height = int(camera_config.get('height', scene_height))
    
    print(f"  📹 Output: {output_path}")
    print(f"  📷 Camera: {camera_width}x{camera_height}")
    print(f"  🎨 Draw speed: {draw_speed}")
    
    # Load hand image if showing hand
    hand_img = None
    hand_mask_inv = None
    if show_hand:
        if hand_path is None:
            hand_path = os.path.join(base_path, 'data', 'images', 'drawing-hand.png')
        
        if os.path.exists(hand_path):
            hand_img = cv2.imread(hand_path, cv2.IMREAD_UNCHANGED)
            if hand_img is not None and hand_img.shape[2] == 4:
                # Extract alpha channel as mask
                hand_mask = hand_img[:, :, 3]
                hand_mask_inv = cv2.bitwise_not(hand_mask)
                hand_img = hand_img[:, :, :3]
                print(f"  ✋ Hand image loaded: {hand_img.shape[1]}x{hand_img.shape[0]}")
            else:
                print(f"  ⚠️ Hand image has no alpha channel, disabling hand")
                show_hand = False
        else:
            print(f"  ⚠️ Hand image not found at {hand_path}, disabling hand")
            show_hand = False
    
    # Initialize video writer
    try:
        if output_path.endswith('.avi'):
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        else:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        
        video_writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (camera_width, camera_height)
        )
        
        if not video_writer.isOpened():
            raise Exception("Failed to open video writer")
        
        print(f"  ✓ Video writer initialized")
        
    except Exception as e:
        print(f"  ❌ Failed to initialize video writer: {e}")
        return {'success': False, 'error': str(e)}
    
    # Sort layers by z_index (draw order)
    layers = scene_config.get('layers', [])
    sorted_layers = sorted(layers, key=lambda x: x.get('z_index', 0))
    
    print(f"  📝 Animating {len(sorted_layers)} layer(s) progressively...")
    
    # Create initial blank canvas
    blank_canvas = compose_scene_with_camera(
        {'layers': []},  # Empty scene
        camera_config,
        scene_width,
        scene_height,
        background,
        base_path,
        verbose=False
    )
    
    total_frames_written = 0
    
    try:
        # Render background if exists
        bg_image = scene_config.get('backgroundImage', None)
        if bg_image:
            bg_scene = {
                'backgroundImage': bg_image,
                'layers': []
            }
            current_canvas = compose_scene_with_camera(
                bg_scene,
                camera_config,
                scene_width,
                scene_height,
                background,
                base_path,
                verbose=False
            )
        else:
            current_canvas = blank_canvas.copy()
        
        # Animate each layer progressively
        for layer_idx, layer in enumerate(sorted_layers):
            layer_type = layer.get('type', 'image')
            layer_id = layer.get('id', f'layer_{layer_idx}')
            
            # Skip if not visible
            if not layer.get('visible', True):
                continue
            
            print(f"    Animating layer {layer_idx + 1}/{len(sorted_layers)}: {layer_type} (id: {layer_id})")
            
            # Compose this layer on top of current canvas
            layer_scene = {
                'layers': [layer]
            }
            
            # Get the full layer image
            layer_full = compose_scene_with_camera(
                layer_scene,
                camera_config,
                scene_width,
                scene_height,
                '#FFFFFF',  # White background for layer
                base_path,
                verbose=False
            )
            
            # Calculate drawing frames based on layer complexity
            # For now, use a fixed number of frames per layer
            layer_duration = layer.get('draw_duration', 2.0)  # seconds
            layer_frames = int(layer_duration * fps)
            
            # Animate layer being drawn progressively
            for frame_idx in range(layer_frames):
                progress = (frame_idx + 1) / layer_frames
                
                # Create progressive reveal using a simple fade-in effect
                # In a real implementation, this would scan pixel by pixel
                frame = current_canvas.copy()
                
                # Blend the layer progressively
                alpha = progress
                frame = cv2.addWeighted(frame, 1.0, layer_full, alpha, 0)
                
                # Add drawing hand if enabled
                if show_hand and hand_img is not None:
                    # Position hand at a representative location
                    # In a real implementation, this would follow the actual drawing path
                    layer_pos_raw = layer.get('position', {'x': scene_width // 2, 'y': scene_height // 2})
                    
                    # Normalize position to dict format (handle both list [x, y] and dict {'x': x, 'y': y})
                    if isinstance(layer_pos_raw, list):
                        if len(layer_pos_raw) >= 2:
                            layer_pos = {'x': layer_pos_raw[0], 'y': layer_pos_raw[1]}
                        else:
                            layer_pos = {'x': scene_width // 2, 'y': scene_height // 2}  # Default to center if list is invalid
                    else:
                        layer_pos = layer_pos_raw
                    
                    # Calculate hand position in camera viewport
                    camera_pos_raw = camera_config.get('position', {'x': 0.5, 'y': 0.5})
                    
                    # Normalize camera position to dict format (handle both list [x, y] and dict {'x': x, 'y': y})
                    if isinstance(camera_pos_raw, list):
                        if len(camera_pos_raw) >= 2:
                            camera_pos = {'x': camera_pos_raw[0], 'y': camera_pos_raw[1]}
                        else:
                            camera_pos = {'x': 0.5, 'y': 0.5}  # Default to center if list is invalid
                    else:
                        camera_pos = camera_pos_raw
                    
                    camera_x = (camera_pos['x'] * scene_width) - (camera_width / 2)
                    camera_y = (camera_pos['y'] * scene_height) - (camera_height / 2)
                    
                    hand_x = int(layer_pos['x'] - camera_x)
                    hand_y = int(layer_pos['y'] - camera_y)
                    
                    # Adjust hand position for drawing progress
                    hand_y = int(hand_y - 50 + (100 * progress))
                    
                    # Overlay hand on frame
                    hand_h, hand_w = hand_img.shape[:2]
                    x1 = max(0, hand_x)
                    y1 = max(0, hand_y)
                    x2 = min(camera_width, hand_x + hand_w)
                    y2 = min(camera_height, hand_y + hand_h)
                    
                    if x2 > x1 and y2 > y1:
                        hx1 = max(0, -hand_x)
                        hy1 = max(0, -hand_y)
                        hx2 = hx1 + (x2 - x1)
                        hy2 = hy1 + (y2 - y1)
                        
                        try:
                            hand_region = hand_img[hy1:hy2, hx1:hx2]
                            mask_region = hand_mask_inv[hy1:hy2, hx1:hx2]
                            frame_region = frame[y1:y2, x1:x2]
                            
                            # Blend hand onto frame
                            for c in range(3):
                                frame_region[:, :, c] = (
                                    frame_region[:, :, c] * (mask_region / 255.0) +
                                    hand_region[:, :, c] * (1 - mask_region / 255.0)
                                ).astype(np.uint8)
                            
                            frame[y1:y2, x1:x2] = frame_region
                        except:
                            pass  # Skip hand if positioning fails
                
                video_writer.write(frame)
                total_frames_written += 1
            
            # Update current canvas to include this layer
            current_canvas = cv2.addWeighted(current_canvas, 1.0, layer_full, 1.0, 0)
        
        # Hold final frame
        final_frames = int(final_hold_duration * fps)
        print(f"    Holding final frame for {final_hold_duration}s ({final_frames} frames)")
        
        for _ in range(final_frames):
            video_writer.write(current_canvas)
            total_frames_written += 1
        
        print(f"  ✓ All frames rendered ({total_frames_written} total)")
        
    except Exception as e:
        print(f"  ❌ Error rendering frames: {e}")
        import traceback
        traceback.print_exc()
        video_writer.release()
        return {'success': False, 'error': str(e)}
    
    finally:
        video_writer.release()
    
    total_duration = total_frames_written / fps
    
    print(f"\n✅ Whiteboard video export complete: {output_path}")
    print(f"   Duration: {total_duration:.2f}s, Frames: {total_frames_written}")
    print("="*60)
    
    return {
        'success': True,
        'output_path': output_path,
        'duration': total_duration,
        'fps': fps,
        'frames': total_frames_written,
        'resolution': f"{camera_width}x{camera_height}"
    }


def ffmpeg_convert(source_vid, dest_vid, platform="linux", crf=18):
    """Convertit la vidéo brute (mp4v) en H.264 compatible avec PyAV.
    
    Args:
        source_vid: Chemin de la vidéo source
        dest_vid: Chemin de la vidéo de destination
        platform: Plateforme cible
        crf: Constant Rate Factor (0-51, lower = better quality, 18 is visually lossless)
    """
    ff_stat = False
    try:
        import av
        src_path = Path(source_vid)
        input_container = av.open(src_path, mode="r")
        
        # Check if input video has any video streams
        if not input_container.streams.video:
            print(f"❌ Erreur: Aucun flux vidéo trouvé dans {source_vid}. Le fichier source peut être vide ou corrompu.")
            input_container.close()
            return False
        
        output_container = av.open(dest_vid, mode="w")
        
        in_stream = input_container.streams.video[0]
        width = in_stream.codec_context.width
        height = in_stream.codec_context.height
        fps = in_stream.average_rate
        
        # set output params
        out_stream = output_container.add_stream("h264", rate=fps)
        out_stream.width = width
        out_stream.height = height
        out_stream.pix_fmt = "yuv420p"
        out_stream.options = {"crf": str(crf)}

        for frame in input_container.decode(video=0):
            packet = out_stream.encode(frame)
            if packet:
                output_container.mux(packet)
                
        packet = out_stream.encode()
        if packet:
            output_container.mux(packet)
            
        output_container.close()
        input_container.close()

        print(f"✅ Conversion FFmpeg réussie. Fichier: {dest_vid}")
        ff_stat = True
        
    except ImportError:
        print("⚠️ AVERTISSEMENT: Le module 'av' (PyAV) n'est pas installé. La conversion H.264 sera ignorée.")
        
    except Exception as e:
        print(f"❌ Erreur lors de la conversion FFmpeg: {e}")
        
    return ff_stat


def extract_frames_from_video(video_path):
    """
    Extract all frames from a video file.
    
    Args:
        video_path: Path to the video file
    
    Returns:
        list: List of frames as numpy arrays (BGR format)
    """
    frames = []
    try:
        import av
        
        container = av.open(video_path, mode='r')
        video_stream = container.streams.video[0]
        
        for frame in container.decode(video=0):
            frame_np = frame.to_ndarray(format='bgr24')
            frames.append(frame_np)
        
        container.close()
        return frames
        
    except ImportError:
        print("⚠️ PyAV library required. Trying with OpenCV...")
        # Fallback to OpenCV
        cap = cv2.VideoCapture(video_path)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frames.append(frame)
        
        cap.release()
        return frames
        
    except Exception as e:
        print(f"❌ Error extracting frames: {e}")
        return frames


def export_additional_formats(video_path, export_formats_list, fps=30):
    """
    Export video to additional formats (GIF, WebM, PNG sequence, etc.).
    
    Args:
        video_path: Path to the source video file
        export_formats_list: List of format strings ('gif', 'webm', 'png', 'webm-alpha', 'lossless')
        fps: Frame rate for export
    
    Returns:
        dict: Dictionary of exported files {format: filepath}
    """
    if not EXPORT_FORMATS_AVAILABLE:
        print("⚠️ Export formats module not available. Skipping additional exports.")
        return {}
    
    if not export_formats_list:
        return {}
    
    print(f"\n📦 Exporting to additional formats: {', '.join(export_formats_list)}")
    
    # Extract frames from video
    print("  🎬 Extracting frames from video...")
    frames = extract_frames_from_video(video_path)
    
    if not frames:
        print("  ❌ No frames extracted. Skipping additional exports.")
        return {}
    
    print(f"  ✅ Extracted {len(frames)} frames")
    
    exported_files = {}
    base_path = os.path.dirname(video_path)
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    
    for format_name in export_formats_list:
        format_lower = format_name.lower()
        
        if format_lower == 'gif':
            output_path = os.path.join(base_path, f"{base_name}.gif")
            # Reduce fps for GIF to keep file size reasonable
            gif_fps = min(10, fps)
            if export_gif(frames, output_path, fps=gif_fps):
                exported_files['gif'] = output_path
        
        elif format_lower == 'webm':
            output_path = os.path.join(base_path, f"{base_name}.webm")
            if export_webm(frames, output_path, fps=fps):
                exported_files['webm'] = output_path
        
        elif format_lower == 'png' or format_lower == 'png-sequence':
            output_dir = os.path.join(base_path, f"{base_name}_frames")
            if export_png_sequence(frames, output_dir):
                exported_files['png-sequence'] = output_dir
        
        elif format_lower == 'webm-alpha' or format_lower == 'transparent':
            output_path = os.path.join(base_path, f"{base_name}_alpha.webm")
            if export_with_transparency(frames, output_path, fps=fps):
                exported_files['webm-alpha'] = output_path
        
        elif format_lower == 'lossless':
            output_path = os.path.join(base_path, f"{base_name}_lossless.mkv")
            if export_lossless(frames, output_path, fps=fps):
                exported_files['lossless'] = output_path
        
        elif format_lower == 'hls':
            # HLS export doesn't need frames extraction, works directly from video
            result = export_hls(video_path, output_dir=base_path, playlist_name=base_name)
            if result and result['success']:
                exported_files['hls'] = result['playlist']
                print(f"  ✅ HLS: {result['segment_count']} segments created")
    
    return exported_files


def generate_transition_frames(frame1, frame2, transition_type, num_frames, fps):
    """Génère des frames de transition entre deux frames.
    
    Args:
        frame1: Frame de fin de la vidéo précédente (numpy array BGR)
        frame2: Frame de début de la vidéo suivante (numpy array BGR)
        transition_type: Type de transition ('none', 'fade', 'wipe', 'push_left', 'push_right', 'iris')
        num_frames: Nombre de frames de transition à générer
        fps: Frame rate de la vidéo
    
    Returns:
        Liste de frames de transition
    """
    if transition_type == 'none' or num_frames == 0:
        return []
    
    transition_frames = []
    
    if transition_type == 'fade':
        # Transition en fondu
        for i in range(num_frames):
            alpha = (i + 1) / (num_frames + 1)
            blended = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            transition_frames.append(blended)
    
    elif transition_type == 'wipe':
        # Transition en balayage de gauche à droite
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            split_x = int(width * progress)
            frame = frame1.copy()
            frame[:, :split_x] = frame2[:, :split_x]
            transition_frames.append(frame)
    
    elif transition_type == 'push_left':
        # Poussée vers la gauche
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            offset = int(width * progress)
            frame = np.zeros_like(frame1)
            
            # Partie de frame1 qui reste visible
            if offset < width:
                frame[:, :width-offset] = frame1[:, offset:]
            
            # Partie de frame2 qui devient visible
            frame[:, width-offset:] = frame2[:, :offset]
            transition_frames.append(frame)
    
    elif transition_type == 'push_right':
        # Poussée vers la droite
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            offset = int(width * progress)
            frame = np.zeros_like(frame1)
            
            # Partie de frame2 qui devient visible
            frame[:, :offset] = frame2[:, width-offset:]
            
            # Partie de frame1 qui reste visible
            if offset < width:
                frame[:, offset:] = frame1[:, :width-offset]
            transition_frames.append(frame)
    
    elif transition_type == 'iris':
        # Transition en iris (cercle qui s'agrandit)
        height, width = frame1.shape[:2]
        center = (width // 2, height // 2)
        max_radius = int(np.sqrt(width**2 + height**2) / 2)
        
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            radius = int(max_radius * progress)
            
            # Créer un masque circulaire
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.circle(mask, center, radius, 255, -1, cv2.LINE_AA)
            mask_3ch = cv2.merge([mask, mask, mask])
            
            # Appliquer le masque
            frame = frame1.copy()
            frame = np.where(mask_3ch == 255, frame2, frame1)
            transition_frames.append(frame)
    
    elif transition_type in ['push_up', 'push_top']:
        # Poussée vers le haut
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            offset = int(height * progress)
            frame = np.zeros_like(frame1)
            
            # Partie de frame1 qui reste visible
            if offset < height:
                frame[:height-offset, :] = frame1[offset:, :]
            
            # Partie de frame2 qui devient visible
            if offset > 0:
                frame[height-offset:, :] = frame2[:offset, :]
            transition_frames.append(frame)
    
    elif transition_type in ['push_down', 'push_bottom']:
        # Poussée vers le bas
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            offset = int(height * progress)
            frame = np.zeros_like(frame1)
            
            # Partie de frame2 qui devient visible
            if offset > 0:
                frame[:offset, :] = frame2[height-offset:, :]
            
            # Partie de frame1 qui reste visible
            if offset < height:
                frame[offset:, :] = frame1[:height-offset, :]
            transition_frames.append(frame)
    
    elif transition_type in ['wipe_left', 'wipeleft']:
        # Balayage de droite à gauche
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            split_x = int(width * (1 - progress))
            frame = frame1.copy()
            frame[:, split_x:] = frame2[:, split_x:]
            transition_frames.append(frame)
    
    elif transition_type in ['wipe_right', 'wiperight']:
        # Balayage de gauche à droite (alias for 'wipe')
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            split_x = int(width * progress)
            frame = frame1.copy()
            frame[:, :split_x] = frame2[:, :split_x]
            transition_frames.append(frame)
    
    elif transition_type in ['wipe_up', 'wipeup']:
        # Balayage de bas en haut
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            split_y = int(height * (1 - progress))
            frame = frame1.copy()
            frame[split_y:, :] = frame2[split_y:, :]
            transition_frames.append(frame)
    
    elif transition_type in ['wipe_down', 'wipedown']:
        # Balayage de haut en bas
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            split_y = int(height * progress)
            frame = frame1.copy()
            frame[:split_y, :] = frame2[:split_y, :]
            transition_frames.append(frame)
    
    elif transition_type in ['fade_to_black', 'fadeblack']:
        # Fondu au noir puis apparition
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.5:
                # Fade to black
                alpha = progress * 2
                black = np.zeros_like(frame1)
                blended = cv2.addWeighted(frame1, 1 - alpha, black, alpha, 0)
            else:
                # Fade from black
                alpha = (progress - 0.5) * 2
                black = np.zeros_like(frame2)
                blended = cv2.addWeighted(black, 1 - alpha, frame2, alpha, 0)
            transition_frames.append(blended)
    
    elif transition_type in ['fade_to_white', 'fadewhite']:
        # Fondu au blanc puis apparition
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.5:
                # Fade to white
                alpha = progress * 2
                white = np.ones_like(frame1) * 255
                blended = cv2.addWeighted(frame1, 1 - alpha, white, alpha, 0)
            else:
                # Fade from white
                alpha = (progress - 0.5) * 2
                white = np.ones_like(frame2) * 255
                blended = cv2.addWeighted(white, 1 - alpha, frame2, alpha, 0)
            transition_frames.append(blended)
            
    elif transition_type in ['erase_board', 'erase_scene', 'eraser']:
        # Effacement du tableau avec la main
        height, width = frame1.shape[:2]
        
        # Charger les images de la gomme
        eraser_img_path = os.path.join(images_path, 'eraser.png')
        eraser_mask_path = os.path.join(images_path, 'eraser-mask.png')
        
        # Fallback si les images n'existent pas
        if not os.path.exists(eraser_img_path):
            eraser_img_path = hand_path
        if not os.path.exists(eraser_mask_path):
            eraser_mask_path = hand_mask_path
            
        # Charger et redimensionner la main/gomme
        eraser_img = cv2.imread(eraser_img_path, cv2.IMREAD_UNCHANGED)
        eraser_mask = cv2.imread(eraser_mask_path, cv2.IMREAD_GRAYSCALE)
        
        # Redimensionner si nécessaire (taille raisonnable par rapport à l'écran)
        target_hand_height = int(height * 0.4)  # 40% de la hauteur de l'écran
        if eraser_img is not None:
            scale = target_hand_height / eraser_img.shape[0]
            new_size = (int(eraser_img.shape[1] * scale), int(eraser_img.shape[0] * scale))
            eraser_img = cv2.resize(eraser_img, new_size)
            if eraser_mask is not None:
                eraser_mask = cv2.resize(eraser_mask, new_size)
        
        # Générer le chemin en zigzag pour couvrir l'écran
        # De haut en bas, gauche à droite
        points = []
        rows = 5  # Nombre de passages horizontaux
        
        # Point de départ (hors écran en haut à gauche)
        points.append((-width*0.1, -height*0.1))
        
        for r in range(rows):
            y = int(height * (r + 0.5) / rows)
            if r % 2 == 0:
                # Gauche vers Droite
                points.append((-width*0.1, y))
                points.append((width*1.1, y))
            else:
                # Droite vers Gauche
                points.append((width*1.1, y))
                points.append((-width*0.1, y))
        
        # Point final (hors écran en bas)
        points.append((width*1.1 if rows % 2 != 0 else -width*0.1, height*1.1))
        
        # Interpoler les points pour avoir une trajectoire fluide
        path_points = []
        for j in range(len(points) - 1):
            p1 = points[j]
            p2 = points[j+1]
            dist = math.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
            steps = int(dist / 20)  # Un point tous les 20 pixels
            for k in range(steps):
                t = k / steps
                x = int(p1[0] + (p2[0] - p1[0]) * t)
                y = int(p1[1] + (p2[1] - p1[1]) * t)
                path_points.append((x, y))
        
        # Ajuster le nombre de frames au chemin généré
        # Si la durée est fixe, on échantillonne le chemin
        total_path_points = len(path_points)
        if total_path_points == 0:
            total_path_points = 1
            path_points = [(width//2, height//2)]
            
        # Créer un masque d'effacement cumulatif
        erase_mask_accum = np.zeros((height, width), dtype=np.uint8)
        
        # Rayon d'effacement (assez large pour tout couvrir)
        erase_radius = int(height / rows * 0.8)
        
        for i in range(num_frames):
            progress = i / num_frames
            
            # Position actuelle sur le chemin
            idx = int(progress * (total_path_points - 1))
            current_pos = path_points[idx]
            
            # Mettre à jour le masque d'effacement
            # On efface là où la main est passée
            cv2.circle(erase_mask_accum, current_pos, erase_radius, 255, -1)
            
            # Créer la frame : frame1 masquée par erase_mask_accum + fond blanc
            # Inverse du masque : 0 = effacé (blanc), 255 = visible (frame1)
            visible_mask = cv2.bitwise_not(erase_mask_accum)
            
            # Appliquer le masque à frame1
            frame_masked = cv2.bitwise_and(frame1, frame1, mask=visible_mask)
            
            # Créer le fond blanc là où c'est effacé
            white_bg = np.ones_like(frame1) * 255
            white_part = cv2.bitwise_and(white_bg, white_bg, mask=erase_mask_accum)
            
            # Combiner
            frame_combined = cv2.add(frame_masked, white_part)
            
            # Ajouter la main par dessus
            if eraser_img is not None:
                # Position de la main (centrée sur le point d'effacement)
                hx = current_pos[0] - eraser_img.shape[1] // 2
                hy = current_pos[1] - eraser_img.shape[0] // 2
                
                # Overlay de la main
                frame_combined = overlay_image_alpha(frame_combined, eraser_img, hx, hy, eraser_mask)
            
            transition_frames.append(frame_combined)
            
        # Ajouter quelques frames de frame2 à la fin (fade in rapide ou cut)
        # Pour l'instant, on finit sur du blanc, donc on peut faire un fade in rapide vers frame2
        # ou juste laisser frame2 apparaître (comme un cut après effacement)
        # Le système de transition s'attend à ce qu'on finisse, la suite sera gérée par le moteur

    
    elif transition_type in ['pan', 'camera_move']:
        # Panoramique - simple fondu (true pan would need scene context)
        # For actual pan, we'd need the full canvas, so we do a cross-fade
        for i in range(num_frames):
            alpha = (i + 1) / (num_frames + 1)
            blended = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            transition_frames.append(blended)
    
    elif transition_type in ['zoom_out_in', 'zoom']:
        # Zoom out puis zoom in
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            if progress < 0.5:
                # Zoom out frame1
                scale = 1.0 + progress * 2  # Scale from 1.0 to 2.0
                new_h, new_w = int(height * scale), int(width * scale)
                if new_h > 0 and new_w > 0:
                    resized = cv2.resize(frame1, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
                    
                    # Crop center - ensure we don't exceed bounds
                    y_offset = (new_h - height) // 2
                    x_offset = (new_w - width) // 2
                    y_end = min(y_offset + height, new_h)
                    x_end = min(x_offset + width, new_w)
                    
                    cropped = resized[y_offset:y_end, x_offset:x_end]
                    
                    # Ensure output frame has correct dimensions
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
                    h_crop, w_crop = cropped.shape[:2]
                    frame[:h_crop, :w_crop] = cropped
                else:
                    frame = frame1.copy()
            else:
                # Zoom in frame2
                local_progress = (progress - 0.5) * 2
                scale = 2.0 - local_progress  # Scale from 2.0 to 1.0
                new_h, new_w = int(height * scale), int(width * scale)
                
                if new_h > 0 and new_w > 0:
                    resized = cv2.resize(frame2, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
                    
                    # Center in canvas
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
                    y_offset = (height - new_h) // 2
                    x_offset = (width - new_w) // 2
                    
                    # Ensure we don't exceed canvas bounds
                    y_offset = max(0, y_offset)
                    x_offset = max(0, x_offset)
                    y_end = min(y_offset + new_h, height)
                    x_end = min(x_offset + new_w, width)
                    
                    h_to_copy = y_end - y_offset
                    w_to_copy = x_end - x_offset
                    
                    if h_to_copy > 0 and w_to_copy > 0:
                        frame[y_offset:y_end, x_offset:x_end] = resized[:h_to_copy, :w_to_copy]
                else:
                    frame = frame2.copy()
            
            transition_frames.append(frame)
    
    elif transition_type == 'reveal':
        # Reveal transition - progressive reveal from top
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            reveal_height = int(height * progress)
            frame = frame1.copy()
            if reveal_height > 0:
                frame[:reveal_height, :] = frame2[:reveal_height, :]
            transition_frames.append(frame)
    
    elif transition_type in ['slide', 'scene_slide']:
        # Scene slide - full scene slides (similar to push_left)
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            offset = int(width * progress)
            frame = np.zeros_like(frame1)
            
            # frame1 slides out to left
            if offset < width:
                frame[:, :width-offset] = frame1[:, offset:]
            
            # frame2 slides in from right
            frame[:, width-offset:] = frame2[:, :offset]
            transition_frames.append(frame)
    
    elif transition_type == 'crossfade_blur':
        # Crossfade with blur effect
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            # Blur both frames progressively
            blur_amount = int(20 * (1 - abs(progress - 0.5) * 2))  # Max blur at 0.5
            if blur_amount > 1:
                if blur_amount % 2 == 0:
                    blur_amount += 1
                blurred1 = cv2.GaussianBlur(frame1, (blur_amount, blur_amount), 0)
                blurred2 = cv2.GaussianBlur(frame2, (blur_amount, blur_amount), 0)
            else:
                blurred1 = frame1
                blurred2 = frame2
            
            # Crossfade between blurred frames
            blended = cv2.addWeighted(blurred1, 1 - progress, blurred2, progress, 0)
            transition_frames.append(blended)
    
    elif transition_type in ['dissolve', 'morph']:
        # Dissolve/morph effect - simple crossfade with slight zoom
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            # Slight zoom effect on frame1 (zoom out)
            scale1 = 1.0 + 0.1 * progress
            new_h1, new_w1 = int(height * scale1), int(width * scale1)
            if new_h1 > 0 and new_w1 > 0:
                resized1 = cv2.resize(frame1, (new_w1, new_h1), interpolation=cv2.INTER_LANCZOS4)
                y1 = (new_h1 - height) // 2
                x1 = (new_w1 - width) // 2
                cropped1 = resized1[y1:y1+height, x1:x1+width]
            else:
                cropped1 = frame1
            
            # Slight zoom effect on frame2 (zoom in from larger)
            scale2 = 1.1 - 0.1 * progress
            new_h2, new_w2 = int(height * scale2), int(width * scale2)
            if new_h2 > 0 and new_w2 > 0:
                resized2 = cv2.resize(frame2, (new_w2, new_h2), interpolation=cv2.INTER_LANCZOS4)
                result2 = np.ones((height, width, 3), dtype=np.uint8) * 255
                y2 = (height - new_h2) // 2
                x2 = (width - new_w2) // 2
                result2[y2:y2+new_h2, x2:x2+new_w2] = resized2
                cropped2 = result2
            else:
                cropped2 = frame2
            
            # Crossfade
            blended = cv2.addWeighted(cropped1, 1 - progress, cropped2, progress, 0)
            transition_frames.append(blended)
    
    elif transition_type in ['box_in', 'box_out']:
        # Box transition - rectangle grows/shrinks
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            if transition_type == 'box_in':
                # Box grows from center
                box_w = int(width * progress)
                box_h = int(height * progress)
            else:
                # Box shrinks to center
                box_w = int(width * (1 - progress))
                box_h = int(height * (1 - progress))
            
            x1 = (width - box_w) // 2
            y1 = (height - box_h) // 2
            
            frame = frame1.copy()
            if box_w > 0 and box_h > 0:
                frame[y1:y1+box_h, x1:x1+box_w] = frame2[y1:y1+box_h, x1:x1+box_w]
            transition_frames.append(frame)
    
    elif transition_type == 'diagonal_wipe':
        # Diagonal wipe from top-left to bottom-right (optimized with numpy)
        height, width = frame1.shape[:2]
        
        # Pre-compute diagonal mask grid (only once)
        y_coords, x_coords = np.ogrid[:height, :width]
        diagonal_grid = (x_coords + y_coords) / (width + height)
        
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            # Create mask using vectorized operations
            mask = (diagonal_grid < progress).astype(np.uint8)
            mask_3ch = np.stack([mask, mask, mask], axis=2)
            
            # Apply mask efficiently
            frame = np.where(mask_3ch, frame2, frame1)
            transition_frames.append(frame)
    
    elif transition_type in ['rotate_transition', 'spin_transition']:
        # Rotate transition - frame1 rotates away, frame2 rotates in
        height, width = frame1.shape[:2]
        center = (width // 2, height // 2)
        
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            
            if progress < 0.5:
                # Rotate frame1 out
                angle = 90 * (progress * 2)  # 0 to 90 degrees
                scale = 1.0 - 0.5 * (progress * 2)  # 1.0 to 0.5
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
                frame = cv2.warpAffine(frame1, rotation_matrix, (width, height),
                                      borderMode=cv2.BORDER_CONSTANT,
                                      borderValue=(255, 255, 255))
            else:
                # Rotate frame2 in
                local_progress = (progress - 0.5) * 2
                angle = -90 + 90 * local_progress  # -90 to 0 degrees
                scale = 0.5 + 0.5 * local_progress  # 0.5 to 1.0
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
                frame = cv2.warpAffine(frame2, rotation_matrix, (width, height),
                                      borderMode=cv2.BORDER_CONSTANT,
                                      borderValue=(255, 255, 255))
            
            transition_frames.append(frame)
    
    elif transition_type in ['clock_wipe', 'radial_wipe']:
        # Clock/radial wipe - wipe in a circular pattern (optimized with numpy)
        height, width = frame1.shape[:2]
        center = (width // 2, height // 2)
        
        # Pre-compute angle grid (only once)
        y_coords, x_coords = np.ogrid[:height, :width]
        dx = x_coords - center[0]
        dy = y_coords - center[1]
        angle_grid = (np.arctan2(dy, dx) * 180 / np.pi + 90) % 360
        
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            angle_end = 360 * progress
            
            # Create mask using vectorized operations
            mask = (angle_grid < angle_end).astype(np.uint8) * 255
            mask_3ch = np.stack([mask, mask, mask], axis=2)
            
            # Apply mask efficiently
            frame = np.where(mask_3ch == 255, frame2, frame1)
            transition_frames.append(frame)
    
    # Animate.css style transition variants
    elif transition_type in ['bounce_transition', 'bounce']:
        # Bounce transition - frame2 bounces in
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            # Apply bounce easing
            bounce_t = progress
            if bounce_t < 0.5:
                bounce_progress = 2 * bounce_t * bounce_t
            else:
                bounce_progress = 1 - 2 * (1 - bounce_t) * (1 - bounce_t)
            # Add bounce effect
            bounce_progress = bounce_progress + 0.1 * np.sin(bounce_progress * np.pi * 4)
            bounce_progress = max(0, min(1, bounce_progress))
            frame = cv2.addWeighted(frame1, 1 - bounce_progress, frame2, bounce_progress, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['flip_transition', 'flip']:
        # Flip transition - 3D flip from frame1 to frame2
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            # First half: flip frame1 out
            # Second half: flip frame2 in
            if progress < 0.5:
                local_progress = progress * 2
                scale_x = 1.0 - local_progress
                new_w = max(1, int(width * scale_x))
                if new_w > 0:
                    resized = cv2.resize(frame1, (new_w, height), interpolation=cv2.INTER_LANCZOS4)
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
                    x_offset = (width - new_w) // 2
                    frame[:, x_offset:x_offset+new_w] = resized
                else:
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
            else:
                local_progress = (progress - 0.5) * 2
                scale_x = local_progress
                new_w = max(1, int(width * scale_x))
                if new_w > 0:
                    resized = cv2.resize(frame2, (new_w, height), interpolation=cv2.INTER_LANCZOS4)
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
                    x_offset = (width - new_w) // 2
                    frame[:, x_offset:x_offset+new_w] = resized
                else:
                    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
            transition_frames.append(frame)
    
    elif transition_type in ['lightspeed_transition', 'lightspeed']:
        # LightSpeed transition - fast skewed transition
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.5:
                # frame1 exits with lightspeed to right
                local_progress = progress * 2
                offset = int(width * local_progress)
                skew = 0.3 * local_progress
                alpha = 1 - local_progress
                M = np.float32([[1, skew, offset], [0, 1, 0]])
                result = cv2.warpAffine(frame1, M, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
            else:
                # frame2 enters with lightspeed from right
                local_progress = (progress - 0.5) * 2
                offset = int(width * (1 - local_progress))
                skew = -0.3 * (1 - local_progress)
                alpha = local_progress
                M = np.float32([[1, skew, offset], [0, 1, 0]])
                result = cv2.warpAffine(frame2, M, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['rotate_in_out', 'rotate_diagonal']:
        # Rotate transition with diagonal rotation
        height, width = frame1.shape[:2]
        center = (width // 2, height // 2)
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.5:
                # Rotate frame1 out
                local_progress = progress * 2
                angle = 45 * local_progress
                scale = 1.0 - 0.3 * local_progress
                alpha = 1 - local_progress
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
                result = cv2.warpAffine(frame1, rotation_matrix, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
            else:
                # Rotate frame2 in
                local_progress = (progress - 0.5) * 2
                angle = -45 * (1 - local_progress)
                scale = 0.7 + 0.3 * local_progress
                alpha = local_progress
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
                result = cv2.warpAffine(frame2, rotation_matrix, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['rubber_band', 'rubberband']:
        # RubberBand transition - elastic effect
        height, width = frame1.shape[:2]
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            # Apply rubber band deformation during transition
            scale_x = 1.0 + 0.2 * np.sin(progress * np.pi * 4)
            scale_y = 1.0 - 0.15 * np.sin(progress * np.pi * 4)
            new_h, new_w = int(height * scale_y), int(width * scale_x)
            
            if new_h > 0 and new_w > 0:
                # Blend between frames
                blended = cv2.addWeighted(frame1, 1 - progress, frame2, progress, 0)
                # Apply rubber band effect
                resized = cv2.resize(blended, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
                frame = np.ones((height, width, 3), dtype=np.uint8) * 255
                y_offset = (height - new_h) // 2
                x_offset = (width - new_w) // 2
                
                if y_offset >= 0 and x_offset >= 0:
                    frame[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
                else:
                    # Handle overflow
                    y_src = max(0, -y_offset)
                    x_src = max(0, -x_offset)
                    y_dst = max(0, y_offset)
                    x_dst = max(0, x_offset)
                    h_copy = min(new_h - y_src, height - y_dst)
                    w_copy = min(new_w - x_src, width - x_dst)
                    frame[y_dst:y_dst+h_copy, x_dst:x_dst+w_copy] = resized[y_src:y_src+h_copy, x_src:x_src+w_copy]
            else:
                frame = cv2.addWeighted(frame1, 1 - progress, frame2, progress, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['swing_transition', 'swing']:
        # Swing transition - pendulum effect
        height, width = frame1.shape[:2]
        center = (width // 2, 0)
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            angle = 15 * np.sin(progress * np.pi * 2)
            alpha = progress
            
            # Apply swing to blended frame
            blended = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            frame = cv2.warpAffine(blended, rotation_matrix, (width, height),
                                  borderMode=cv2.BORDER_CONSTANT,
                                  borderValue=(255, 255, 255))
            transition_frames.append(frame)
    
    elif transition_type in ['roll_transition', 'roll']:
        # Roll transition - rolling effect
        height, width = frame1.shape[:2]
        center = (width // 2, height // 2)
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.5:
                # Roll frame1 out
                local_progress = progress * 2
                offset = int(width * local_progress)
                angle = 360 * local_progress
                alpha = 1 - local_progress
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
                rotation_matrix[0, 2] += offset
                result = cv2.warpAffine(frame1, rotation_matrix, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
            else:
                # Roll frame2 in
                local_progress = (progress - 0.5) * 2
                offset = int(width * (local_progress - 1))
                angle = -360 * (1 - local_progress)
                alpha = local_progress
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
                rotation_matrix[0, 2] += offset
                result = cv2.warpAffine(frame2, rotation_matrix, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(white, 1 - alpha, result, alpha, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['hinge_transition', 'hinge']:
        # Hinge transition - frame1 rotates away like a hinge
        height, width = frame1.shape[:2]
        center = (0, 0)
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.7:
                # Hinge rotation of frame1
                local_progress = progress / 0.7
                angle = 90 * local_progress
                alpha = 1.0
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
                if progress > 0.5:
                    # Add falling motion
                    rotation_matrix[1, 2] += int(height * ((progress - 0.5) / 0.2) * 1.5)
                    alpha = 1.0 - ((progress - 0.5) / 0.2) * 0.5
                result = cv2.warpAffine(frame1, rotation_matrix, (width, height),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
                white = np.ones((height, width, 3), dtype=np.uint8) * 255
                frame = cv2.addWeighted(result, alpha, white, 1 - alpha, 0)
            else:
                # Fade in frame2
                local_progress = (progress - 0.7) / 0.3
                frame = cv2.addWeighted(np.ones((height, width, 3), dtype=np.uint8) * 255, 
                                       1 - local_progress, frame2, local_progress, 0)
            transition_frames.append(frame)
    
    elif transition_type in ['jack_in_box', 'jackinbox']:
        # Jack in the box transition
        height, width = frame1.shape[:2]
        center = (width // 2, height)
        for i in range(num_frames):
            progress = (i + 1) / (num_frames + 1)
            if progress < 0.3:
                # frame1 fades out
                local_progress = progress / 0.3
                frame = cv2.addWeighted(frame1, 1 - local_progress, 
                                       np.ones((height, width, 3), dtype=np.uint8) * 255, 
                                       local_progress, 0)
            else:
                # frame2 pops up with bounce
                local_progress = (progress - 0.3) / 0.7
                # Apply bounce easing
                bounce_progress = local_progress
                if bounce_progress < 0.6:
                    bounce_progress = bounce_progress / 0.6
                    bounce_scale = 0.1 + 0.9 * (1 - (1 - bounce_progress) ** 2)
                else:
                    bounce_progress = (bounce_progress - 0.6) / 0.4
                    bounce_scale = 1.0 + 0.1 * np.sin(bounce_progress * np.pi * 2)
                
                offset = int(height * 0.5 * (1 - local_progress))
                angle = 30 * (1 - local_progress)
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, bounce_scale)
                rotation_matrix[1, 2] += offset
                frame = cv2.warpAffine(frame2, rotation_matrix, (width, height),
                                      borderMode=cv2.BORDER_CONSTANT,
                                      borderValue=(255, 255, 255))
            transition_frames.append(frame)
    
    return transition_frames


def concatenate_videos(video_paths, output_path, transition_type='none', transition_duration=0.7, per_slide_transitions=None, crf=18):
    """Concatène plusieurs vidéos en une seule vidéo finale avec transitions optionnelles.
    
    Args:
        video_paths: Liste des chemins des vidéos à concaténer
        output_path: Chemin de sortie pour la vidéo combinée
        transition_type: Type de transition par défaut ('none', 'fade', 'wipe', 'push_left', 'push_right', 'iris')
        transition_duration: Durée de la transition en secondes (par défaut)
        per_slide_transitions: Liste de dicts avec configs de transition par slide
        crf: Constant Rate Factor for video quality (0-51, lower = better quality)
    """
    try:
        import av
        
        if not video_paths:
            raise ValueError("Aucune vidéo à concaténer")
        
        if len(video_paths) == 1:
            # Si une seule vidéo, copier simplement
            shutil.copy2(video_paths[0], output_path)
            print(f"✅ Vidéo unique copiée: {output_path}")
            return True
        
        print(f"🔗 Concaténation de {len(video_paths)} vidéos...")
        if transition_type != 'none':
            print(f"   Transition: {transition_type} ({transition_duration}s)")
        
        # Ouvrir le premier fichier pour obtenir les paramètres
        first_container = av.open(video_paths[0], mode="r")
        first_stream = first_container.streams.video[0]
        width = first_stream.codec_context.width
        height = first_stream.codec_context.height
        fps = first_stream.average_rate
        first_container.close()
        
        # Calculer le nombre de frames de transition
        num_transition_frames = int(float(fps) * transition_duration)
        
        # Créer le conteneur de sortie
        output_container = av.open(output_path, mode="w")
        out_stream = output_container.add_stream("h264", rate=fps)
        out_stream.width = width
        out_stream.height = height
        out_stream.pix_fmt = "yuv420p"
        out_stream.options = {"crf": str(crf)}
        
        last_frame = None
        
        # Concaténer toutes les vidéos
        for i, video_path in enumerate(video_paths):
            print(f"  Ajout de la vidéo {i+1}/{len(video_paths)}: {os.path.basename(video_path)}")
            input_container = av.open(video_path, mode="r")
            
            first_frame_of_video = None
            frames_list = []
            
            # Lire toutes les frames de cette vidéo
            for frame in input_container.decode(video=0):
                frames_list.append(frame)
            
            input_container.close()
            
            # Ajouter la transition si ce n'est pas la première vidéo
            if i > 0 and last_frame is not None and len(frames_list) > 0:
                first_frame_of_video = frames_list[0]
                
                # Déterminer le type et la durée de transition pour cette slide
                current_transition_type = transition_type
                current_transition_duration = transition_duration
                
                # Si une configuration par slide existe, l'utiliser
                if per_slide_transitions and i - 1 < len(per_slide_transitions):
                    slide_trans_config = per_slide_transitions[i - 1]
                    if 'type' in slide_trans_config:
                        current_transition_type = slide_trans_config['type']
                    if 'duration' in slide_trans_config:
                        current_transition_duration = slide_trans_config['duration']
                
                # Calculer le nombre de frames pour cette transition
                current_num_transition_frames = int(float(fps) * current_transition_duration)
                
                # Ajouter des frames de pause avant la transition si spécifié
                pause_duration = 0
                if per_slide_transitions and i - 1 < len(per_slide_transitions):
                    pause_duration = per_slide_transitions[i - 1].get('pause_before', 0)
                
                if pause_duration > 0:
                    num_pause_frames = int(float(fps) * pause_duration)
                    print(f"    Ajout d'une pause de {pause_duration}s ({num_pause_frames} frames)")
                    last_frame_np = last_frame.to_ndarray(format='bgr24')
                    if last_frame_np.shape[:2] != (height, width):
                        last_frame_np = cv2.resize(last_frame_np, (width, height), interpolation=cv2.INTER_LANCZOS4)
                    
                    for _ in range(num_pause_frames):
                        av_frame = av.VideoFrame.from_ndarray(last_frame_np, format='bgr24')
                        av_frame.pts = None
                        packets = out_stream.encode(av_frame)
                        for packet in packets:
                            output_container.mux(packet)
                
                # Afficher la transition utilisée
                if current_transition_type != 'none':
                    print(f"    Transition: {current_transition_type} ({current_transition_duration}s)")
                
                # Convertir les frames PyAV en numpy arrays
                last_frame_np = last_frame.to_ndarray(format='bgr24')
                first_frame_np = first_frame_of_video.to_ndarray(format='bgr24')
                
                # Redimensionner les frames si nécessaire pour correspondre à la résolution de sortie
                if last_frame_np.shape[:2] != (height, width):
                    last_frame_np = cv2.resize(last_frame_np, (width, height), interpolation=cv2.INTER_LANCZOS4)
                if first_frame_np.shape[:2] != (height, width):
                    first_frame_np = cv2.resize(first_frame_np, (width, height), interpolation=cv2.INTER_LANCZOS4)
                
                # Générer les frames de transition
                transition_frames = generate_transition_frames(
                    last_frame_np, first_frame_np, current_transition_type, 
                    current_num_transition_frames, float(fps)
                )
                
                # Encoder les frames de transition
                for trans_frame in transition_frames:
                    # Convertir numpy array en PyAV frame
                    av_frame = av.VideoFrame.from_ndarray(trans_frame, format='bgr24')
                    av_frame.pts = None
                    # encode() retourne une liste de packets
                    packets = out_stream.encode(av_frame)
                    for packet in packets:
                        output_container.mux(packet)
            
            # Ajouter toutes les frames de cette vidéo
            # Pour assurer la compatibilité avec les frames de transition,
            # convertir les frames décodées en numpy puis en VideoFrame
            for frame in frames_list:
                # Convertir en numpy puis recréer le frame
                frame_np = frame.to_ndarray(format='bgr24')
                
                # Redimensionner si nécessaire pour correspondre à la résolution de sortie
                if frame_np.shape[:2] != (height, width):
                    frame_np = cv2.resize(frame_np, (width, height), interpolation=cv2.INTER_LANCZOS4)
                
                av_frame = av.VideoFrame.from_ndarray(frame_np, format='bgr24')
                # encode() retourne une liste de packets
                packets = out_stream.encode(av_frame)
                for packet in packets:
                    output_container.mux(packet)
            
            # Sauvegarder la dernière frame pour la transition suivante
            if len(frames_list) > 0:
                last_frame = frames_list[-1]
        
        # Finaliser l'encodage - appeler encode() en boucle jusqu'à ce qu'il n'y ait plus de packets
        try:
            while True:
                packets = out_stream.encode()
                if not packets:
                    break
                for packet in packets:
                    output_container.mux(packet)
        except Exception:
            # L'encoder peut signaler EOF lors du flush, c'est normal
            pass
        
        output_container.close()
        
        # Vérifier que le fichier a bien été créé
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            print(f"✅ Concaténation réussie: {output_path}")
            return True
        else:
            print(f"❌ Le fichier de sortie n'a pas été créé correctement")
            return False
        
    except ImportError:
        print("❌ ERREUR: Le module 'av' (PyAV) est requis pour la concaténation de vidéos.")
        print("   Installez-le avec: pip install av")
        return False
        
    except Exception as e:
        # Vérifier si le fichier existe malgré l'erreur (PyAV peut rapporter des erreurs même en cas de succès)
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            print(f"✅ Concaténation réussie: {output_path}")
            print(f"   (Note: PyAV a rapporté une erreur mais le fichier est valide)")
            return True
        else:
            print(f"❌ Erreur lors de la concaténation: {e}")
            return False


def initiate_sketch_sync(image_path, split_len, frame_rate, object_skip_rate, bg_object_skip_rate, main_img_duration, callback, save_path_param=None, which_platform="linux", export_json=False, aspect_ratio='original', crf=DEFAULT_CRF, watermark_path=None, watermark_position='bottom-right', watermark_opacity=0.5, watermark_scale=0.1, mode='draw', coloriage_pattern='diagonal', fast_mode=False, enable_audio=True):
    """Version synchrone de initiate_sketch pour l'exécution en ligne de commande (sans Kivy Clock).
    
    Args:
        mode: Animation mode ('draw', 'coloriage', 'path_follow', etc.)
        coloriage_pattern: Pattern for coloriage mode ('diagonal', 'horizontal', 'vertical')
        save_path_param: Custom save path (uses global save_path if None)
    """
    global platform, save_path
    platform = which_platform
    
    # Use custom save_path if provided, otherwise use global
    if save_path_param is None:
        save_path_param = save_path
    final_result = {"status": False, "message": "Initial load"}
    try:
        if not (os.path.exists(hand_path) and os.path.exists(hand_mask_path)):
            raise FileNotFoundError(f"Fichiers de main manquants. Attendu dans: {images_path}")
            
        image_bgr = cv2.imread(image_path)
        if image_bgr is None:
             raise ValueError(f"Impossible de lire l'image: {image_path}")
             
        mask_path = None 

        now = datetime.datetime.now()
        current_time = str(now.strftime("%H%M%S"))
        current_date = str(now.strftime("%Y%m%d"))
        
        video_save_name = f"vid_{current_date}_{current_time}.mp4" 
        save_video_path = os.path.join(save_path_param, video_save_name)
        ffmpeg_file_name = f"vid_{current_date}_{current_time}_h264.mp4"
        ffmpeg_video_path = os.path.join(save_path_param, ffmpeg_file_name)
        json_file_name = f"animation_{current_date}_{current_time}.json"
        json_export_path = os.path.join(save_path_param, json_file_name)
        os.makedirs(os.path.dirname(save_video_path), exist_ok=True)
        print(f"Chemin de sauvegarde brut: {save_video_path}")

        # Calculate dimensions based on aspect ratio
        img_ht, img_wd = image_bgr.shape[0], image_bgr.shape[1]
        
        if aspect_ratio != 'original':
            img_wd, img_ht = calculate_aspect_ratio_dimensions(img_wd, img_ht, aspect_ratio)
            print(f"Ratio d'aspect: {aspect_ratio}, Résolution cible: {img_wd}x{img_ht}")
            # Apply padding to maintain aspect ratio
            image_bgr = apply_aspect_ratio_padding(image_bgr, img_wd, img_ht)
        else:
            original_aspect_ratio = img_wd / img_ht
            img_ht = find_nearest_res(img_ht)
            new_aspect_wd = int(img_ht * original_aspect_ratio)
            img_wd = find_nearest_res(new_aspect_wd)
            print(f"Résolution cible: {img_wd}x{img_ht}")

        variables = AllVariables(
            frame_rate=frame_rate, resize_wd=img_wd, resize_ht=img_ht, split_len=split_len, 
            object_skip_rate=object_skip_rate, bg_object_skip_rate=bg_object_skip_rate, 
            end_gray_img_duration_in_sec=main_img_duration, export_json=export_json,
            watermark_path=watermark_path, watermark_position=watermark_position,
            watermark_opacity=watermark_opacity, watermark_scale=watermark_scale,
            enable_audio=enable_audio, fast_mode=fast_mode
        )
        
        # Apply fast mode settings if enabled
        if fast_mode:
            print("🚀 Mode rendu ultra-rapide activé!")
            # Reduce frame rate
            variables.frame_rate = 15
            # Increase skip rate (faster drawing)
            variables.object_skip_rate = max(1, variables.object_skip_rate * 2)
            # Disable audio in fast mode
            variables.enable_audio = False
            print(f"   - Résolution: {variables.resize_wd}x{variables.resize_ht} (Inchangée pour préserver le layout)")
            print(f"   - FPS: {variables.frame_rate}")
            print(f"   - Skip rate: {variables.object_skip_rate}")
            print(f"   - Audio: Désactivé")
            
        # Explicit no-audio flag overrides everything (already handled by enable_audio arg, but double check)
        if not enable_audio:
            variables.enable_audio = False


        draw_whiteboard_animations(
            image_bgr, mask_path, hand_path, hand_mask_path, save_video_path, variables,
            mode=mode, coloriage_pattern=coloriage_pattern
        )
        
        # Export JSON if requested
        if export_json:
            export_animation_json(variables, json_export_path)
        
        ff_stat = ffmpeg_convert(source_vid=save_video_path, dest_vid=ffmpeg_video_path, platform=platform, crf=crf)
        
        if ff_stat:
            final_result = {"status": True, "message": f"{ffmpeg_video_path}"}
            os.unlink(save_video_path)
            print(f"Vidéo brute supprimée: {save_video_path}")
        else:
            final_result = {"status": True, "message": f"{save_video_path}"} 
        
        # Add JSON path to result if exported
        if export_json:
            final_result["json_path"] = json_export_path

    except Exception as e:
        final_result = {"status": False, "message": f"Erreur fatale: {e}"}

    callback(final_result)


def process_multiple_images(image_paths, split_len, frame_rate, object_skip_rate, bg_object_skip_rate, main_img_duration, which_platform="linux", export_json=False, transition='none', transition_duration=0.7, per_slide_config=None, aspect_ratio='original', crf=DEFAULT_CRF, watermark_path=None, watermark_position='bottom-right', watermark_opacity=0.5, watermark_scale=0.1, audio_config=None, background_music=None, music_volume=0.5, music_fade_in=0, music_fade_out=0, enable_typewriter_sound=False, enable_drawing_sound=False, save_path_param=None, from_scene=None, to_scene=None, fast_mode=False, enable_audio=True):
    """Traite plusieurs images et génère une vidéo combinée.
    
    Args:
        image_paths: Liste des chemins des images à traiter
        split_len: Taille de la grille pour le dessin
        frame_rate: Images par seconde
        object_skip_rate: Vitesse de dessin
        bg_object_skip_rate: Taux de saut pour l'arrière-plan
        main_img_duration: Durée de l'image finale en secondes
        which_platform: Plateforme ('linux', 'android', etc.)
        export_json: Exporter les données d'animation au format JSON
        transition: Type de transition ('none', 'fade', 'wipe', 'push_left', 'push_right', 'iris')
        transition_duration: Durée de la transition en secondes
        per_slide_config: Configuration par slide (dict avec clés 'slides' et 'transitions')
        aspect_ratio: Target aspect ratio ('original', '1:1', '16:9', '9:16')
        crf: Video quality (0-51, lower = better quality)
        watermark_path: Path to watermark image
        watermark_position: Position of watermark
        watermark_opacity: Opacity of watermark (0.0-1.0)
        watermark_scale: Scale of watermark relative to frame width
        audio_config: Audio configuration dictionary
        background_music: Path to background music file
        music_volume: Background music volume (0.0-1.0)
        music_fade_in: Music fade-in duration in seconds
        music_fade_out: Music fade-out duration in seconds
        enable_typewriter_sound: Enable typewriter sounds for text animations
        enable_drawing_sound: Enable drawing sounds for animations
        save_path_param: Custom save path (uses global save_path if None)
    """
    global platform, save_path
    platform = which_platform
    
    # Use custom save_path if provided, otherwise use global
    if save_path_param is None:
        save_path_param = save_path
    
    # Check if we have slides with layers configuration
    has_slides_config = False
    num_slides = 0
    if per_slide_config:
        if 'slides' in per_slide_config:
            num_slides = len(per_slide_config['slides'])
            has_slides_config = True
        elif 'layers' in per_slide_config:
            # Single scene config without 'slides' wrapper - wrap it
            per_slide_config = {
                'slides': [per_slide_config],
                'canvas_width': per_slide_config.get('canvas_width', 1920),
                'canvas_height': per_slide_config.get('canvas_height', 1080)
            }
            # Map sceneCameras to cameras at root level (only if cameras doesn't exist or is empty)
            if 'sceneCameras' in per_slide_config['slides'][0]:
                if 'cameras' not in per_slide_config['slides'][0] or not per_slide_config['slides'][0]['cameras']:
                    per_slide_config['slides'][0]['cameras'] = per_slide_config['slides'][0]['sceneCameras']
            per_slide_config['slides'][0]['index'] = 0
            num_slides = 1
            has_slides_config = True
    
    # If no image paths and no slides config, error
    if not image_paths and not has_slides_config:
        return {"status": False, "message": "Aucune image fournie"}
    
    # Apply scene selection filters if provided
    scene_range_start = from_scene if from_scene is not None else 0
    scene_range_end = to_scene if to_scene is not None else None
    
    # Filter slides/images based on scene selection
    if has_slides_config and per_slide_config and 'slides' in per_slide_config:
        # Filter slides based on scene range
        all_slides = per_slide_config['slides']
        
        if scene_range_end is not None:
            # Inclusive end range
            filtered_slides = [s for i, s in enumerate(all_slides) if scene_range_start <= i <= scene_range_end]
        else:
            # From scene_range_start to end
            filtered_slides = [s for i, s in enumerate(all_slides) if i >= scene_range_start]
        
        # Update slide indices to maintain correct sequence
        for new_idx, slide in enumerate(filtered_slides):
            slide['original_index'] = slide.get('index', new_idx + scene_range_start)
            slide['index'] = new_idx
        
        per_slide_config['slides'] = filtered_slides
        num_slides = len(filtered_slides)
        
        if from_scene is not None or to_scene is not None:
            range_desc = f"[{scene_range_start}"
            if scene_range_end is not None:
                range_desc += f"-{scene_range_end}]"
            else:
                range_desc += f"-end]"
            print(f"\n🎯 Mode Sélection de Scène: {range_desc}")
            print(f"   Scènes sélectionnées: {num_slides} sur {len(all_slides)}")
    elif not has_slides_config and image_paths:
        # Filter image paths based on scene range
        if scene_range_end is not None:
            image_paths = image_paths[scene_range_start:scene_range_end + 1]
        else:
            image_paths = image_paths[scene_range_start:]
        
        if from_scene is not None or to_scene is not None:
            range_desc = f"[{scene_range_start}"
            if scene_range_end is not None:
                range_desc += f"-{scene_range_end}]"
            else:
                range_desc += f"-end]"
            print(f"\n🎯 Mode Sélection d'Image: {range_desc}")
    
    # Determine how many items to process
    if has_slides_config:
        # Use slides from config
        num_items = num_slides
        print("\n" + "="*60)
        print(f"🎬 TRAITEMENT DE {num_items} SLIDE(S) DEPUIS LA CONFIGURATION")
        print("="*60)
    else:
        # Use image paths
        num_items = len(image_paths)
        print("\n" + "="*60)
        print(f"🎬 TRAITEMENT DE {num_items} IMAGE(S)")
        print("="*60)
    
    generated_videos = []
    json_exports = []
    
    # Créer un horodatage unique pour cette série
    now = datetime.datetime.now()
    current_time = str(now.strftime("%H%M%S"))
    current_date = str(now.strftime("%Y%m%d"))
    series_id = f"{current_date}_{current_time}"
    
    # Initialize audio manager if audio is requested
    audio_manager = None
    total_video_duration = 0.0
    
    # Check if per_slide_config has audio configuration
    has_embedded_audio = False
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    # Also check if any slide has audio configuration
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    print(f"\n{'='*60}")
    print(f"🔍 [AUDIO_LOG] VÉRIFICATION DE LA CONFIGURATION AUDIO")
    print(f"{'='*60}")
    print(f"📊 [AUDIO_LOG] AUDIO_MODULE_AVAILABLE: {AUDIO_MODULE_AVAILABLE}")
    print(f"📊 [AUDIO_LOG] PYDUB_AVAILABLE: {PYDUB_AVAILABLE}")
    print(f"📊 [AUDIO_LOG] audio_config: {audio_config}")
    print(f"📊 [AUDIO_LOG] background_music: {background_music}")
    print(f"📊 [AUDIO_LOG] enable_typewriter_sound: {enable_typewriter_sound}")
    print(f"📊 [AUDIO_LOG] enable_drawing_sound: {enable_drawing_sound}")
    print(f"📊 [AUDIO_LOG] has_embedded_audio: {has_embedded_audio}")
    
    if AUDIO_MODULE_AVAILABLE and PYDUB_AVAILABLE and (audio_config or background_music or enable_typewriter_sound or enable_drawing_sound or has_embedded_audio):
        print("\n✅ [AUDIO_LOG] Audio Support Enabled")
        audio_manager = AudioManager(frame_rate=frame_rate)
        
        # Load audio configuration from file if provided
        if audio_config:
            print(f"\n📂 [AUDIO_LOG] Chargement de la configuration audio depuis: {audio_config}")
            if os.path.exists(audio_config):
                try:
                    with open(audio_config, 'r', encoding='utf-8') as f:
                        audio_cfg = json.load(f)
                    print(f"✅ [AUDIO_LOG] Audio configuration loaded: {audio_config}")
                    print(f"📋 [AUDIO_LOG] Configuration: {json.dumps(audio_cfg, indent=2)}")
                    
                    # Process global audio configuration
                    if 'audio' in audio_cfg:
                        print(f"🎵 [AUDIO_LOG] Processing global audio configuration...")
                        process_audio_config(audio_cfg['audio'], audio_manager)
                    else:
                        print(f"⚠️ [AUDIO_LOG] No 'audio' key in configuration")
                except Exception as e:
                    print(f"❌ [AUDIO_LOG] Error loading audio config: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"❌ [AUDIO_LOG] Audio config file not found: {audio_config}")
        
        # Load background music from CLI argument
        if background_music and os.path.exists(background_music):
            print(f"\n🎵 [AUDIO_LOG] Chargement de la musique de fond depuis CLI: {background_music}")
            audio_manager.load_background_music(
                background_music,
                volume=music_volume,
                loop=True,
                fade_in=music_fade_in,
                fade_out=music_fade_out
            )
        
        # Process embedded audio configuration from per_slide_config
        if has_embedded_audio and per_slide_config and 'audio' in per_slide_config:
            print(f"\n📂 [AUDIO_LOG] Traitement de la configuration audio intégrée dans le fichier de config")
            try:
                print(f"🎵 [AUDIO_LOG] Processing global audio configuration from config file...")
                if AUDIO_MODULE_AVAILABLE:
                    process_audio_config(per_slide_config['audio'], audio_manager)
                    print(f"✅ [AUDIO_LOG] Global audio configuration processed successfully")
                else:
                    print(f"⚠️ [AUDIO_LOG] Audio module not available, skipping audio processing")
            except Exception as e:
                print(f"❌ [AUDIO_LOG] Error processing embedded audio config: {e}")
                import traceback
                traceback.print_exc()
    elif (audio_config or background_music or enable_typewriter_sound or enable_drawing_sound or has_embedded_audio):
        print(f"\n❌ [AUDIO_LOG] Audio requested but requirements not met:")
        print(f"   [AUDIO_LOG] - AUDIO_MODULE_AVAILABLE: {AUDIO_MODULE_AVAILABLE}")
        print(f"   [AUDIO_LOG] - PYDUB_AVAILABLE: {PYDUB_AVAILABLE}")
        if has_embedded_audio:
            print(f"   [AUDIO_LOG] - Embedded audio configuration detected in config file")
        print("⚠️ [AUDIO_LOG] Audio features disabled.")
        print("   [AUDIO_LOG] Install with: pip install pydub")
    else:
        print(f"\n⚪ [AUDIO_LOG] Aucune configuration audio fournie")
    
    print(f"{'='*60}\n")
    
    # Préparer les configurations de transition par slide
    transition_configs = []
    
    # Track cumulative slide start times for audio processing
    slide_start_times = []
    cumulative_time = 0.0
    
    # Traiter chaque slide/image
    for idx in range(1, num_items + 1):
        # Determine if this is an image-based or layer-based slide
        slide_config = {}
        layers = None
        image_path = None
        
        if has_slides_config:
            # Get slide config from configuration
            # First try to find by explicit index field
            for slide_cfg in per_slide_config['slides']:
                if slide_cfg.get('index') == idx - 1:
                    slide_config = slide_cfg
                    break
            
            # If no slide matched by index, use array position (fallback for slides without 'index' field)
            if not slide_config and idx - 1 < len(per_slide_config['slides']):
                slide_config = per_slide_config['slides'][idx - 1]
            
            # Map sceneCameras to cameras if present (for compatibility)
            # Only map if cameras doesn't exist or is empty
            if 'sceneCameras' in slide_config:
                if 'cameras' not in slide_config or not slide_config['cameras']:
                    slide_config['cameras'] = slide_config['sceneCameras']
            
            layers = slide_config.get('layers', None)
            image_path = slide_config.get('image_path', None)
            
            # If image_path specified in slide config, use it
            if image_path:
                if not os.path.isabs(image_path):
                    image_path = os.path.join(base_path, image_path)
            # Otherwise check if there's a corresponding image in image_paths
            elif image_paths and idx <= len(image_paths):
                image_path = image_paths[idx - 1]
        else:
            # Traditional mode: use image from image_paths
            image_path = image_paths[idx - 1] if idx <= len(image_paths) else None
            # Check for slide config even without layers
            if per_slide_config and 'slides' in per_slide_config:
                for slide_cfg in per_slide_config['slides']:
                    if slide_cfg.get('index') == idx - 1:
                        slide_config = slide_cfg
                        break
        
        if layers:
            print(f"\n📝 Slide {idx}/{num_items}: Couches de texte/images")
        elif image_path:
            print(f"\n📷 Image {idx}/{num_items}: {os.path.basename(image_path)}")
        else:
            print(f"\n⚠️ Slide {idx}/{num_items}: Aucune source (ignorée)")
            continue
        
        print("-" * 60)
        
        try:
            # Read image if available
            image_bgr = None
            mask_path = None
            
            if image_path:
                if not os.path.exists(image_path):
                    print(f"⚠️ Image ignorée (introuvable): {image_path}")
                    continue
                
                # Lire l'image pour vérifier
                image_bgr = cv2.imread(image_path)
                if image_bgr is None:
                    print(f"⚠️ Image ignorée (illisible): {image_path}")
                    continue
            
            # Noms de fichiers pour cette slide
            video_save_name = f"vid_{series_id}_img{idx}.mp4"
            save_video_path = os.path.join(save_path_param, video_save_name)
            ffmpeg_file_name = f"vid_{series_id}_img{idx}_h264.mp4"
            ffmpeg_video_path = os.path.join(save_path_param, ffmpeg_file_name)
            json_file_name = f"animation_{series_id}_img{idx}.json"
            json_export_path = os.path.join(save_path_param, json_file_name)
            
            os.makedirs(save_path_param, exist_ok=True)
            
            # Calculer la résolution basée sur le ratio d'aspect
            if image_bgr is not None:
                img_ht, img_wd = image_bgr.shape[0], image_bgr.shape[1]
                
                if aspect_ratio != 'original':
                    img_wd, img_ht = calculate_aspect_ratio_dimensions(img_wd, img_ht, aspect_ratio)
                    print(f"  Ratio d'aspect: {aspect_ratio}, Résolution cible: {img_wd}x{img_ht}")
                    # Apply padding to maintain aspect ratio
                    image_bgr = apply_aspect_ratio_padding(image_bgr, img_wd, img_ht)
                else:
                    original_aspect_ratio = img_wd / img_ht
                    img_ht = find_nearest_res(img_ht)
                    new_aspect_wd = int(img_ht * original_aspect_ratio)
                    img_wd = find_nearest_res(new_aspect_wd)
                    print(f"  Résolution cible: {img_wd}x{img_ht}")
            else:
                # No image provided, use default resolution or get from config
                # Default to 1920x1080 for text-only slides
                img_wd = 1920
                img_ht = 1080
                if aspect_ratio == '1:1':
                    img_wd, img_ht = 1080, 1080
                elif aspect_ratio == '9:16':
                    img_wd, img_ht = 1080, 1920
                elif aspect_ratio == '16:9':
                    img_wd, img_ht = 1920, 1080
                print(f"  Résolution par défaut (texte uniquement): {img_wd}x{img_ht}")
            
            # Check for canvas dimensions in config and scale positions if needed
            canvas_width = per_slide_config.get('canvas_width', 1920) if per_slide_config else 1920
            canvas_height = per_slide_config.get('canvas_height', 1080) if per_slide_config else 1080
            
            # Calculate scaling factors if canvas dimensions differ from target dimensions
            scale_x = img_wd / canvas_width
            scale_y = img_ht / canvas_height
            
            if scale_x != 1.0 or scale_y != 1.0:
                print(f"  📏 Canvas original: {canvas_width}x{canvas_height}")
                print(f"  📏 Scaling positions: x={scale_x:.3f}, y={scale_y:.3f}")
                
                # Scale all layer positions
                if layers:
                    for layer in layers:
                        if 'position' in layer and layer['position']:
                            layer['position']['x'] = layer['position']['x'] * scale_x
                            layer['position']['y'] = layer['position']['y'] * scale_y
                        
                        # Scale text positions within text_config
                        if 'text_config' in layer and layer['text_config']:
                            text_cfg = layer['text_config']
                            if 'position' in text_cfg and text_cfg['position']:
                                text_cfg['position']['x'] = text_cfg['position']['x'] * scale_x
                                text_cfg['position']['y'] = text_cfg['position']['y'] * scale_y
            
            # Layers and slide_config already retrieved above
            if layers:
                print(f"  🎨 Mode multi-couches détecté ({len(layers)} couche(s))")
                # Composer les couches en une seule image (for non-layered animation path)
                # Note: For layered animation, we pass layers directly
                # image_bgr = compose_layers(layers, img_wd, img_ht, base_path)
            
            # Utiliser les paramètres de la slide ou les valeurs par défaut
            slide_skip_rate = slide_config.get('skip_rate', object_skip_rate)
            slide_duration = slide_config.get('duration', main_img_duration)
            slide_mode = slide_config.get('mode', 'draw')
            slide_coloriage_pattern = slide_config.get('coloriage_pattern', 'diagonal')
            
            # Pour les slides intermédiaires (pas la dernière), vérifier si une durée est spécifiée
            is_last_image = (idx == num_items)
            if not is_last_image and 'duration' not in slide_config:
                # Si pas de durée spécifiée pour slide intermédiaire, utiliser 0
                slide_duration = 0
            
            print(f"  Vitesse de dessin (skip-rate): {slide_skip_rate}")
            print(f"  Durée de la slide: {slide_duration}s")
            if slide_mode != 'draw':
                print(f"  Mode d'animation: {slide_mode}")
                if slide_mode == 'coloriage':
                    print(f"  Pattern de coloriage: {slide_coloriage_pattern}")
            
            # Process slide-level audio if audio manager is available
            if audio_manager is not None and slide_config:
                # Store slide start time
                slide_start_times.append((idx, cumulative_time, slide_config))
                # Note: We'll process all slide audio after videos are generated and we know exact durations
            
            # Stocker la config de transition pour plus tard
            transition_config = {}
            
            # Check for transition directly on the slide
            if slide_config and 'transition' in slide_config:
                transition_config = slide_config['transition']
            # Fallback to global transitions list
            elif per_slide_config and 'transitions' in per_slide_config:
                # Chercher la config de transition après cette slide
                for trans_cfg in per_slide_config['transitions']:
                    if trans_cfg.get('after_slide') == idx - 1:
                        transition_config = trans_cfg
                        break
            transition_configs.append(transition_config)
            
            # Créer les variables
            variables = AllVariables(
                frame_rate=frame_rate, resize_wd=img_wd, resize_ht=img_ht, split_len=split_len,
                object_skip_rate=slide_skip_rate, bg_object_skip_rate=bg_object_skip_rate,
                end_gray_img_duration_in_sec=slide_duration, export_json=export_json,
                watermark_path=watermark_path, watermark_position=watermark_position,
                watermark_opacity=watermark_opacity, watermark_scale=watermark_scale,
                enable_audio=enable_audio, fast_mode=fast_mode
            )
            
            # Apply fast mode settings if enabled
            if fast_mode:
                print("🚀 Mode rendu ultra-rapide activé!")
                # Reduce frame rate
                variables.frame_rate = 15
                # Increase skip rate (faster drawing)
                variables.object_skip_rate = max(1, variables.object_skip_rate * 2)
                # Disable audio in fast mode
                variables.enable_audio = False
                print(f"   - Résolution: {variables.resize_wd}x{variables.resize_ht} (Inchangée pour préserver le layout)")
                print(f"   - FPS: {variables.frame_rate}")
                print(f"   - Skip rate: {variables.object_skip_rate}")
                print(f"   - Audio: Désactivé")
                
            # Explicit no-audio flag overrides everything (already handled by enable_audio arg, but double check)
            if not enable_audio:
                variables.enable_audio = False
            
            # Générer l'animation (avec ou sans couches)
            if layers:
                # Animation multi-couches
                draw_layered_whiteboard_animations(
                    layers, hand_path, hand_mask_path, save_video_path, variables, base_path, slide_config
                )
            else:
                # Animation simple d'une seule image
                draw_whiteboard_animations(
                    image_bgr, mask_path, hand_path, hand_mask_path, save_video_path, variables,
                    mode=slide_mode, coloriage_pattern=slide_coloriage_pattern
                )
            
            # Export JSON si demandé
            if export_json:
                export_animation_json(variables, json_export_path)
                json_exports.append(json_export_path)
            
            # Convertir en H.264
            ff_stat = ffmpeg_convert(source_vid=save_video_path, dest_vid=ffmpeg_video_path, platform=platform, crf=crf)
            
            if ff_stat:
                generated_videos.append(ffmpeg_video_path)
                os.unlink(save_video_path)
                print(f"  ✅ Vidéo générée: {os.path.basename(ffmpeg_video_path)}")
            else:
                generated_videos.append(save_video_path)
                print(f"  ✅ Vidéo générée (sans conversion): {os.path.basename(save_video_path)}")
            
            # Update cumulative time for next slide
            # Note: We'll calculate exact duration from the video file later
            # For now, estimate based on frame count if available
            if audio_manager is not None:
                # Rough estimate: we'll refine this later with actual video duration
                estimated_duration = slide_duration
                cumulative_time += estimated_duration
        
        except Exception as e:
            print(f"  ❌ Erreur lors du traitement de l'image {idx}: {e}")
            continue
    
    # Vérifier qu'au moins une vidéo a été générée
    if not generated_videos:
        return {"status": False, "message": "Aucune vidéo n'a pu être générée"}
    
    # Concaténer les vidéos si plusieurs
    if len(generated_videos) > 1:
        print("\n" + "="*60)
        print("🔗 COMBINAISON DES VIDÉOS")
        print("="*60)
        
        combined_video_name = f"vid_{series_id}_combined.mp4"
        combined_video_path = os.path.join(save_path_param, combined_video_name)
        
        concat_success = concatenate_videos(
            generated_videos, 
            combined_video_path, 
            transition_type=transition, 
            transition_duration=transition_duration,
            per_slide_transitions=transition_configs,
            crf=crf
        )
        
        if concat_success:
            # Add audio to video if audio manager was initialized
            if audio_manager is not None:
                print("\n" + "="*60)
                print("🔊 [AUDIO_LOG] AJOUT DE L'AUDIO À LA VIDÉO COMBINÉE")
                print("="*60)
                
                # Calculate total video duration by inspecting the final video
                try:
                    print(f"📊 [AUDIO_LOG] Calcul de la durée de la vidéo combinée...")
                    import av
                    with av.open(combined_video_path) as container:
                        if container.streams.video:
                            stream = container.streams.video[0]
                            duration_seconds = float(stream.duration * stream.time_base)
                            audio_manager.set_total_duration(duration_seconds)
                            print(f"✅ [AUDIO_LOG] Video duration: {duration_seconds:.2f}s")
                        else:
                            print(f"⚠️ [AUDIO_LOG] No video stream found in container")
                except Exception as e:
                    print(f"❌ [AUDIO_LOG] Could not determine video duration: {e}")
                    import traceback
                    traceback.print_exc()
                
                # Process slide-level audio now that we know exact timing
                if slide_start_times:
                    print(f"\n🎵 [AUDIO_LOG] Processing slide-level audio ({len(slide_start_times)} slides)...")
                    for slide_idx, start_time, slide_cfg in slide_start_times:
                        print(f"   [AUDIO_LOG] Slide {slide_idx} à {start_time:.2f}s")
                        if AUDIO_MODULE_AVAILABLE:
                            process_slide_audio(slide_cfg, audio_manager, start_time)
                else:
                    print(f"⚠️ [AUDIO_LOG] No slide-level audio to process")
                
                # Export mixed audio
                temp_audio_path = os.path.join(save_path_param, f"audio_{series_id}.wav")
                print(f"\n💾 [AUDIO_LOG] Export de l'audio mixé vers: {temp_audio_path}")
                if audio_manager.export_audio(temp_audio_path, format="wav"):
                    # Create final video with audio
                    final_video_name = f"vid_{series_id}_combined_with_audio.mp4"
                    final_video_path = os.path.join(save_path_param, final_video_name)
                    
                    print(f"\n🎬 [AUDIO_LOG] Combinaison vidéo + audio...")
                    if add_audio_to_video(combined_video_path, temp_audio_path, final_video_path):
                        # Remove temporary audio file
                        try:
                            os.unlink(temp_audio_path)
                            print(f"  🗑️ [AUDIO_LOG] Temporary audio file removed")
                        except:
                            pass
                        
                        # Remove video without audio
                        try:
                            os.unlink(combined_video_path)
                            print(f"  🗑️ [AUDIO_LOG] Video without audio removed")
                        except:
                            pass
                        
                        # Update path to point to video with audio
                        combined_video_path = final_video_path
                        print(f"✅ [AUDIO_LOG] Final video with audio: {combined_video_path}")
                    else:
                        print("❌ [AUDIO_LOG] Failed to add audio to video. Using video without audio.")
                        # Clean up temp audio file
                        try:
                            os.unlink(temp_audio_path)
                        except:
                            pass
                else:
                    print("❌ [AUDIO_LOG] Failed to export audio. Video will have no audio.")
            else:
                print(f"\n⚪ [AUDIO_LOG] No audio manager initialized, skipping audio addition")
            
            # Supprimer les vidéos individuelles après concaténation réussie
            for video_path in generated_videos:
                try:
                    os.unlink(video_path)
                    print(f"  🗑️ Vidéo intermédiaire supprimée: {os.path.basename(video_path)}")
                except Exception as e:
                    print(f"  ⚠️ Impossible de supprimer {os.path.basename(video_path)}: {e}")
            
            result = {
                "status": True,
                "message": combined_video_path,
                "images_processed": len(image_paths),
                "videos_generated": len(generated_videos)
            }
            
            if json_exports:
                result["json_paths"] = json_exports
            
            return result
        else:
            # Échec de la concaténation, garder les vidéos individuelles
            result = {
                "status": True,
                "message": "Vidéos individuelles générées (échec de la concaténation): " + ", ".join([os.path.basename(v) for v in generated_videos]),
                "individual_videos": generated_videos,
                "images_processed": len(image_paths),
                "videos_generated": len(generated_videos)
            }
            
            if json_exports:
                result["json_paths"] = json_exports
            
            return result
    else:
        # Une seule vidéo générée
        single_video_path = generated_videos[0]
        
        # Add audio to video if audio manager was initialized
        if audio_manager is not None:
            print("\n" + "="*60)
            print("🔊 [AUDIO_LOG] AJOUT DE L'AUDIO À LA VIDÉO UNIQUE")
            print("="*60)
            
            # Calculate total video duration by inspecting the final video
            try:
                print(f"📊 [AUDIO_LOG] Calcul de la durée de la vidéo...")
                import av
                with av.open(single_video_path) as container:
                    if container.streams.video:
                        stream = container.streams.video[0]
                        duration_seconds = float(stream.duration * stream.time_base)
                        audio_manager.set_total_duration(duration_seconds)
                        print(f"✅ [AUDIO_LOG] Video duration: {duration_seconds:.2f}s")
                    else:
                        print(f"⚠️ [AUDIO_LOG] No video stream found in container")
            except Exception as e:
                print(f"❌ [AUDIO_LOG] Could not determine video duration: {e}")
                import traceback
                traceback.print_exc()
            
            # Process slide-level audio now that we know exact timing
            if slide_start_times:
                print(f"\n🎵 [AUDIO_LOG] Processing slide-level audio ({len(slide_start_times)} slides)...")
                for slide_idx, start_time, slide_cfg in slide_start_times:
                    print(f"   [AUDIO_LOG] Slide {slide_idx} à {start_time:.2f}s")
                    if AUDIO_MODULE_AVAILABLE:
                        process_slide_audio(slide_cfg, audio_manager, start_time)
            else:
                print(f"⚠️ [AUDIO_LOG] No slide-level audio to process")
            
            # Export mixed audio
            temp_audio_path = os.path.join(save_path_param, f"audio_{series_id}.wav")
            print(f"\n💾 [AUDIO_LOG] Export de l'audio mixé vers: {temp_audio_path}")
            if audio_manager.export_audio(temp_audio_path, format="wav"):
                # Create final video with audio
                base_name = os.path.splitext(os.path.basename(single_video_path))[0]
                final_video_name = f"{base_name}_with_audio.mp4"
                final_video_path = os.path.join(save_path_param, final_video_name)
                
                print(f"\n🎬 [AUDIO_LOG] Combinaison vidéo + audio...")
                if add_audio_to_video(single_video_path, temp_audio_path, final_video_path):
                    # Remove temporary audio file
                    try:
                        os.unlink(temp_audio_path)
                        print(f"  🗑️ [AUDIO_LOG] Temporary audio file removed")
                    except:
                        pass
                    
                    # Remove video without audio
                    try:
                        os.unlink(single_video_path)
                        print(f"  🗑️ [AUDIO_LOG] Video without audio removed")
                    except:
                        pass
                    
                    # Update path to point to video with audio
                    single_video_path = final_video_path
                    print(f"✅ [AUDIO_LOG] Final video with audio: {single_video_path}")
                else:
                    print("❌ [AUDIO_LOG] Failed to add audio to video. Using video without audio.")
                    # Clean up temp audio file
                    try:
                        os.unlink(temp_audio_path)
                    except:
                        pass
            else:
                print("❌ [AUDIO_LOG] Failed to export audio. Video will have no audio.")
        else:
            print(f"\n⚪ [AUDIO_LOG] No audio manager initialized, skipping audio addition")
        
        result = {
            "status": True,
            "message": single_video_path,
            "images_processed": 1,
            "videos_generated": 1
        }
        
        if json_exports:
            result["json_path"] = json_exports[0]
        
        return result


def get_split_lens(image_path):
    """ Obtient la résolution de l'image (redimensionnée) et les diviseurs communs (split_lens). """
    final_return = {"image_res": "None", "split_lens": []}
    try:
        image_bgr = cv2.imread(image_path)
        if image_bgr is None:
             raise ValueError(f"Impossible de lire l'image: {image_path}")
             
        img_ht, img_wd = image_bgr.shape[0], image_bgr.shape[1]
        aspect_ratio = img_wd / img_ht
        img_ht = find_nearest_res(img_ht)
        new_aspect_wd = int(img_ht * aspect_ratio)
        img_wd = find_nearest_res(new_aspect_wd)
        
        hcf_list = common_divisors(img_ht, img_wd)
        filename = os.path.basename(image_path)
        
        final_return["split_lens"] = hcf_list
        final_return["image_res"] = f"{filename}, résolution vidéo cible: {img_wd}x{img_ht}"
    except Exception as e:
        final_return["image_res"] = f"Erreur lors de la lecture de l'image. {e}"
        print(f"Erreur lors de l'obtention des split lens: {e}")
        
    return final_return

# --- Configuration CLI (Ligne de Commande) ---

def main():
    """Fonction principale pour gérer les arguments CLI et lancer l'animation."""
    parser = argparse.ArgumentParser(
        description="Crée une vidéo d'animation style tableau blanc à partir d'une ou plusieurs images. "
        "Utilisez aussi --get-split-lens [image_path] pour voir les valeurs 'split_len' recommandées.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Best Practices / Meilleures Pratiques:

For Best Quality / Pour la Meilleure Qualité:
  - Use high-resolution source images (1920x1080 or higher)
    Utilisez des images source haute résolution (1920x1080 ou plus)
  - Keep simplify_factor at default (0.002) for SVG conversion
    Gardez simplify_factor par défaut (0.002) pour la conversion SVG
  - Avoid aggressive skip_rate values (use 5-10 range)
    Évitez les valeurs skip_rate agressives (utilisez 5-10)
  - Let LANCZOS4 handle all scaling automatically
    Laissez LANCZOS4 gérer toute la mise à l'échelle automatiquement

For Best Performance / Pour les Meilleures Performances:
  - Pre-scale images to target resolution
    Pré-dimensionnez les images à la résolution cible
  - Use simpler shapes when possible
    Utilisez des formes plus simples quand possible
  - Reduce number of path points in SVG
    Réduisez le nombre de points de chemin dans le SVG
  - Consider preview mode for testing (--preview)
    Considérez le mode preview pour les tests (--preview)

For Transparency / Pour la Transparence:
  - Use apply_final_fill: false for overlays
    Utilisez apply_final_fill: false pour les superpositions
  - Use final_fill_color for consistent branding
    Utilisez final_fill_color pour une image de marque cohérente
  - Test with different backgrounds to verify transparency
    Testez avec différents arrière-plans pour vérifier la transparence
  - Check alpha channel in output if needed
    Vérifiez le canal alpha dans la sortie si nécessaire

See SVG_CONVERSION_BEST_PRACTICES.md for detailed guide.
Voir SVG_CONVERSION_BEST_PRACTICES.md pour le guide détaillé.
        """
    )
    
    parser.add_argument(
        'image_paths', 
        type=str, 
        nargs='*', 
        default=None,
        help="Le(s) chemin(s) du/des fichier(s) image(s) à animer (ex: image1.png image2.png image3.png)"
    )

    parser.add_argument(
        '--split-len', 
        type=int, 
        default=DEFAULT_SPLIT_LEN,
        help=f"Taille de grille pour le dessin. Par défaut: {DEFAULT_SPLIT_LEN}. Utilisez des diviseurs de la résolution pour de meilleurs résultats."
    )
    parser.add_argument(
        '--frame-rate', 
        type=int, 
        default=DEFAULT_FRAME_RATE,
        help=f"Images par seconde (FPS). Par défaut: {DEFAULT_FRAME_RATE}."
    )
    parser.add_argument(
        '--skip-rate', 
        type=int, 
        default=DEFAULT_OBJECT_SKIP_RATE,
        help=f"Vitesse de dessin. Plus grand = plus rapide. Par défaut: {DEFAULT_OBJECT_SKIP_RATE}."
    )
    parser.add_argument(
        '--bg-skip-rate', 
        type=int, 
        default=DEFAULT_BG_OBJECT_SKIP_RATE,
        help=f"Taux de saut pour l'arrière-plan (non utilisé ici sans masques). Par défaut: {DEFAULT_BG_OBJECT_SKIP_RATE}."
    )
    parser.add_argument(
        '--duration', 
        type=int, 
        default=DEFAULT_MAIN_IMG_DURATION,
        help=f"Durée en secondes de l'image finale. Par défaut: {DEFAULT_MAIN_IMG_DURATION}."
    )
    
    parser.add_argument(
        '--mode',
        type=str,
        default='draw',
        choices=['draw', 'coloriage', 'eraser', 'eraser_smart', 'flood_fill', 'path_follow', 'path_follow_then_color', 'morph', 'kivg_draw'],
        help="Mode d'animation (par défaut: draw). Choix: draw, coloriage, eraser, eraser_smart, flood_fill, path_follow, path_follow_then_color, morph, kivg_draw."
    )
    
    parser.add_argument(
        '--coloriage-pattern',
        type=str,
        default='diagonal',
        choices=['diagonal', 'horizontal', 'vertical'],
        help="Pattern de coloriage (par défaut: diagonal). Choix: diagonal, horizontal, vertical. Utilisé uniquement avec --mode coloriage ou path_follow_then_color."
    )
    
    parser.add_argument(
        '--transition',
        type=str,
        default='none',
        choices=['none', 'fade', 'wipe', 'push_left', 'push_right', 'iris', 'erase_board', 'erase_scene', 'eraser'],
        help="Type de transition entre les slides (par défaut: none). Disponible: none, fade, wipe, push_left, push_right, iris, erase_board."
    )
    
    parser.add_argument(
        '--transition-duration',
        type=float,
        default=0.7,
        help="Durée de la transition en secondes (par défaut: 0.7). Voir ANIMATION_TIMING_IMPROVEMENTS.md pour des recommandations détaillées."
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help="Chemin vers un fichier JSON pour une configuration personnalisée par slide (durée, vitesse, transitions, etc.)."
    )
    
    parser.add_argument(
        '--export-json',
        action='store_true',
        help="Exporte les données d'animation au format JSON (séquence de dessin, positions de la main, etc.)."
    )
    
    parser.add_argument(
        '--aspect-ratio',
        type=str,
        default='original',
        choices=['original', '1:1', '16:9', '9:16'],
        help="Ratio d'aspect de la vidéo (par défaut: original). Choix: original, 1:1, 16:9, 9:16."
    )
    
    parser.add_argument(
        '--quality',
        type=int,
        default=DEFAULT_CRF,
        choices=range(0, 52),
        metavar='0-51',
        help=f"Qualité vidéo (CRF: 0-51, plus bas = meilleure qualité, par défaut: {DEFAULT_CRF}). Valeurs recommandées: 18 (visually lossless), 23 (high quality), 28 (medium)."
    )
    
    parser.add_argument(
        '--watermark',
        type=str,
        default=None,
        help="Chemin vers l'image de filigrane (watermark) à appliquer sur la vidéo."
    )
    
    parser.add_argument(
        '--watermark-position',
        type=str,
        default='bottom-right',
        choices=['top-left', 'top-right', 'bottom-left', 'bottom-right', 'center'],
        help="Position du filigrane (par défaut: bottom-right)."
    )
    
    parser.add_argument(
        '--watermark-opacity',
        type=float,
        default=0.5,
        help="Opacité du filigrane (0.0 à 1.0, par défaut: 0.5)."
    )
    
    parser.add_argument(
        '--watermark-scale',
        type=float,
        default=0.1,
        help="Échelle du filigrane par rapport à la largeur de la vidéo (0.0 à 1.0, par défaut: 0.1)."
    )
    
    # Intelligent eraser arguments
    parser.add_argument(
        '--eraser-detect-overlap',
        action='store_true',
        help="Active la détection de contenu superposé pour l'effacement intelligent (mode eraser_smart)."
    )
    
    parser.add_argument(
        '--eraser-suggest',
        action='store_true',
        help="Suggère les zones sûres à effacer avant d'appliquer l'effacement (mode eraser_smart)."
    )
    
    parser.add_argument(
        '--eraser-target-layers',
        type=str,
        nargs='*',
        default=None,
        help="Liste des IDs de couches à cibler pour l'effacement (mode eraser_smart)."
    )
    
    # Layer morphing arguments
    parser.add_argument(
        '--morph-type',
        type=str,
        default='crossfade',
        choices=['blend', 'crossfade', 'dissolve'],
        help="Type de morphing entre couches (par défaut: crossfade). Choix: blend, crossfade, dissolve."
    )
    
    parser.add_argument(
        '--morph-frames',
        type=int,
        default=30,
        help="Nombre d'images intermédiaires pour chaque transition de morphing (par défaut: 30)."
    )
    
    parser.add_argument(
        '--morph-hold-duration',
        type=int,
        default=15,
        help="Nombre d'images pour maintenir chaque couche avant la transition (par défaut: 15)."
    )
    
    parser.add_argument(
        '--morph-align-content',
        action='store_true',
        help="Active l'alignement intelligent du contenu lors du morphing."
    )
    
    parser.add_argument(
        '--get-split-lens', 
        action='store_true',
        help="Affiche les valeurs 'split_len' recommandées pour le chemin d'image fourni, puis quitte."
    )
    
    # Performance optimization arguments
    parser.add_argument(
        '--preview',
        action='store_true',
        help="Mode preview: rendu rapide basse qualité pour tester (50%% résolution, qualité réduite)."
    )
    
    parser.add_argument(
        '--quality-preset',
        type=str,
        choices=['preview', 'draft', 'standard', 'high', 'ultra'],
        default=None,
        help="Préréglage de qualité (override --quality et --skip-rate). Choix: preview, draft, standard, high, ultra."
    )
    
    parser.add_argument(
        '--enable-checkpoints',
        action='store_true',
        help="Active les points de contrôle pour reprendre les rendus interrompus."
    )
    
    parser.add_argument(
        '--resume',
        type=str,
        default=None,
        metavar='CHECKPOINT_ID',
        help="Reprendre un rendu depuis un point de contrôle (ID du checkpoint)."
    )
    
    parser.add_argument(
        '--list-checkpoints',
        action='store_true',
        help="Affiche tous les points de contrôle disponibles et quitte."
    )
    
    parser.add_argument(
        '--background',
        action='store_true',
        help="Exécute le rendu en arrière-plan avec fichier de statut (render_status.json)."
    )
    
    parser.add_argument(
        '--batch',
        type=str,
        nargs='+',
        metavar='CONFIG_FILE',
        help="Mode batch: traite plusieurs fichiers de configuration en série."
    )
    
    parser.add_argument(
        '--batch-parallel',
        action='store_true',
        help="Active le traitement parallèle en mode batch (utilise plusieurs CPU)."
    )
    
    parser.add_argument(
        '--threads',
        type=int,
        default=None,
        metavar='N',
        help="Nombre de threads pour le traitement parallèle (par défaut: auto-détecté)."
    )
    
    parser.add_argument(
        '--memory-efficient',
        action='store_true',
        help="Active le mode optimisation mémoire pour les grandes vidéos."
    )
    
    # Export format arguments
    parser.add_argument(
        '--export-formats',
        type=str,
        nargs='+',
        choices=['gif', 'webm', 'png', 'png-sequence', 'webm-alpha', 'transparent', 'lossless', 'hls'],
        default=None,
        metavar='FORMAT',
        help="Formats d'export supplémentaires. Choix: gif (animé), webm (vidéo web), png/png-sequence (séquence d'images), webm-alpha (avec transparence), lossless (sans perte), hls (streaming adaptatif). Peut spécifier plusieurs formats."
    )
    
    parser.add_argument(
        '--social-preset',
        type=str,
        default=None,
        choices=['youtube', 'youtube-shorts', 'tiktok', 'instagram-feed', 'instagram-story', 
                 'instagram-reel', 'facebook', 'twitter', 'linkedin'],
        help="Preset pour plateformes de médias sociaux (définit résolution, ratio, format optimal)."
    )
    
    parser.add_argument(
        '--list-presets',
        action='store_true',
        help="Affiche tous les presets de médias sociaux disponibles et quitte."
    )
    
    # Audio arguments
    parser.add_argument(
        '--audio-config',
        type=str,
        default=None,
        help="Chemin vers un fichier JSON de configuration audio (musique de fond, effets sonores, voix off, etc.)."
    )
    
    parser.add_argument(
        '--background-music',
        type=str,
        default=None,
        help="Chemin vers un fichier audio pour la musique de fond (mp3, wav, ogg, etc.)."
    )
    
    parser.add_argument(
        '--music-volume',
        type=float,
        default=0.5,
        help="Volume de la musique de fond (0.0 à 1.0, par défaut: 0.5)."
    )
    
    parser.add_argument(
        '--music-fade-in',
        type=float,
        default=0.0,
        help="Durée du fade-in de la musique en secondes (par défaut: 0)."
    )
    
    parser.add_argument(
        '--music-fade-out',
        type=float,
        default=0.0,
        help="Durée du fade-out de la musique en secondes (par défaut: 0)."
    )
    
    parser.add_argument(
        '--enable-typewriter-sound',
        action='store_true',
        help="Active les sons de machine à écrire pour les animations de texte."
    )
    
    parser.add_argument(
        '--enable-drawing-sound',
        action='store_true',
        help="Active les sons de dessin pour les animations de tracé."
    )
    
    parser.add_argument(
        '--audio-output',
        type=str,
        default=None,
        help="Chemin pour exporter l'audio mixé séparément (wav, mp3, etc.)."
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default=None,
        help="Répertoire personnalisé pour sauvegarder les vidéos exportées (par défaut: save_videos)."
    )
    
    parser.add_argument(
        '--fast',
        action='store_true',
        help="Active le mode rendu ultra-rapide (basse résolution, FPS réduit, pas d'audio, encodage rapide)."
    )
    
    parser.add_argument(
        '--no-audio',
        action='store_true',
        help="Désactive complètement le traitement audio."
    )
    
    # SVG cache management arguments
    parser.add_argument(
        '--svg-cache-stats',
        action='store_true',
        help="Affiche les statistiques du cache SVG et quitte."
    )
    
    parser.add_argument(
        '--svg-cache-clear',
        action='store_true',
        help="Efface le cache SVG et quitte."
    )
    
    parser.add_argument(
        '--svg-cache-list',
        action='store_true',
        help="Liste tous les fichiers SVG en cache et quitte."
    )
    
    # Scene selection arguments for preview mode
    parser.add_argument(
        '--from-scene',
        type=int,
        default=None,
        metavar='N',
        help="Démarrer la génération vidéo à partir de la scène N (0-indexed). Utile pour le mode preview multi-scène."
    )
    
    parser.add_argument(
        '--to-scene',
        type=int,
        default=None,
        metavar='N',
        help="Terminer la génération vidéo à la scène N (0-indexed, inclusive). Combiné avec --from-scene pour générer une plage de scènes."
    )
    
    # Font configuration generation
    parser.add_argument(
        '--generate-font-config',
        action='store_true',
        help="Génère ou met à jour fonts.json avec les polices système disponibles et quitte."
    )
    
    parser.add_argument(
        '--list-fonts',
        action='store_true',
        help="Liste toutes les polices système disponibles et quitte."
    )

    args = parser.parse_args()
    
    # Handle SVG cache management commands
    if args.svg_cache_stats or args.svg_cache_clear or args.svg_cache_list:
        if SVG_CACHE_AVAILABLE:
            svg_cache = get_svg_cache()
            if args.svg_cache_stats:
                svg_cache.print_stats()
            elif args.svg_cache_list:
                svg_cache.list_cached_files()
            elif args.svg_cache_clear:
                svg_cache.clear()
        else:
            print("❌ SVG cache module not available.")
        return
    
    # Handle list presets command
    if args.list_presets:
        if EXPORT_FORMATS_AVAILABLE:
            print_social_media_presets()
        else:
            print("❌ Export formats module not available.")
        return
    
    # Handle font configuration commands
    if args.generate_font_config:
        print("🔧 Generating font configuration...")
        generate_font_config()
        return
    
    if args.list_fonts:
        list_available_fonts()
        return
    
    # Handle social media preset
    if args.social_preset:
        if EXPORT_FORMATS_AVAILABLE:
            preset = get_social_media_preset(args.social_preset)
            if preset:
                print(f"\n📱 Applying social media preset: {args.social_preset}")
                print(f"   {preset['description']}")
                
                # Override aspect ratio based on preset
                if preset['aspect_ratio'] == '16:9':
                    args.aspect_ratio = '16:9'
                elif preset['aspect_ratio'] == '9:16':
                    args.aspect_ratio = '9:16'
                elif preset['aspect_ratio'] == '1:1':
                    args.aspect_ratio = '1:1'
                
                # Set frame rate
                args.frame_rate = preset['fps']
                
                print(f"   - Aspect ratio: {preset['aspect_ratio']}")
                print(f"   - Resolution: {preset['resolution'][0]}x{preset['resolution'][1]}")
                print(f"   - FPS: {preset['fps']}")
                print(f"   - Format: {preset['format'].upper()}")
            else:
                print(f"❌ Preset '{args.social_preset}' not found.")
                return
        else:
            print("❌ Export formats module not available.")
            return
    
    # Initialize performance optimizer if available
    performance_optimizer = None
    checkpoint_manager = None
    
    if PERFORMANCE_MODULE_AVAILABLE:
        # Handle list checkpoints command
        if args.list_checkpoints:
            checkpoint_manager = RenderCheckpoint()
            checkpoints = checkpoint_manager.list_checkpoints()
            
            if not checkpoints:
                print("📋 No checkpoints found.")
            else:
                print("📋 Available checkpoints:")
                print("-" * 60)
                for checkpoint_id, mtime in checkpoints:
                    mtime_str = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
                    print(f"  {checkpoint_id}  (modified: {mtime_str})")
                print("-" * 60)
            return
        
        # Handle batch processing
        if args.batch:
            print(f"📦 Batch mode: processing {len(args.batch)} configuration(s)")
            results = process_batch(
                args.batch,
                parallel=args.batch_parallel,
                max_workers=args.threads or 2
            )
            
            # Process each config in batch
            for i, config_file in enumerate(args.batch):
                print(f"\n{'='*60}")
                print(f"Processing {i+1}/{len(args.batch)}: {config_file}")
                print(f"{'='*60}")
                
                # Temporarily override args.config
                original_config = args.config
                args.config = config_file
                
                # Note: Full batch processing would recursively call the render
                # For now, we just prepare the structure
                results[i]['status'] = 'ready'
                
                args.config = original_config
            
            print(f"\n✅ Batch processing prepared for {len(args.batch)} configurations")
            return
        
        # Handle background rendering
        if args.background:
            print("🔄 Background rendering mode enabled")
            print("   Status will be written to: render_status.json")
            
            # Create progress tracker with status file
            progress_tracker = ProgressTracker()
            progress_tracker.set_status_file("render_status.json")
        
        # Apply quality preset if specified
        if args.quality_preset:
            preset_settings = parse_quality_preset(args.quality_preset)
            args.quality = preset_settings['quality']
            
            # Apply skip rate multiplier
            if hasattr(args, 'skip_rate'):
                args.skip_rate = int(args.skip_rate * preset_settings['skip_rate_multiplier'])
            
            print(f"🎨 Quality preset '{args.quality_preset}' applied:")
            print(f"   - Quality (CRF): {args.quality}")
            print(f"   - Skip rate multiplier: {preset_settings['skip_rate_multiplier']}")
        
        # Apply preview mode
        if args.preview:
            print("👁️  Preview mode enabled (50% resolution, faster rendering)")
            # Resolution will be reduced during processing
        
        # Initialize optimizer
        performance_optimizer = PerformanceOptimizer(
            enable_multithreading=args.threads is not None,
            max_workers=args.threads,
            enable_checkpoints=args.enable_checkpoints,
            checkpoint_interval=100,
            enable_preview=args.preview,
            preview_scale=0.5
        )
        
        checkpoint_manager = performance_optimizer.checkpoint_manager if args.enable_checkpoints else None
        
        if args.enable_checkpoints:
            print("💾 Checkpoints enabled (saves every 100 frames)")
        
        if args.memory_efficient:
            print("🧠 Memory-efficient mode enabled")
    
    if not (os.path.exists(hand_path) and os.path.exists(hand_mask_path)):
        print("\n❌ ERREUR DE CONFIGURATION: Les images de la main (drawing-hand.png et hand-mask.png) sont introuvables.")
        sys.exit(1)

    # --- Mode de vérification des 'split-lens' ---
    if args.get_split_lens:
        if not args.image_paths or len(args.image_paths) == 0:
            print("Erreur: Vous devez spécifier le chemin de l'image après --get-split-lens.")
            return

        path_to_check = args.image_paths[0]
        if not os.path.exists(path_to_check):
             print(f"Erreur: Le chemin d'image spécifié est introuvable: {path_to_check}")
             return
             
        res_info = get_split_lens(path_to_check)
        print("\n" + "="*50)
        print("INFOS DE RÉSOLUTION ET VALEURS 'SPLIT_LEN' RECOMMANDÉES")
        print("="*50)
        print(res_info['image_res'])
        print(f"Valeurs 'split_len' suggérées (diviseurs communs de la résolution cible):")
        print(res_info['split_lens'])
        print("\nUtilisez l'une de ces valeurs avec l'argument --split-len.")
        print("="*50 + "\n")
        return

    # Charger la configuration personnalisée si fournie
    per_slide_config = None
    has_layers_config = False
    if args.config:
        if not os.path.exists(args.config):
            print(f"❌ Erreur: Fichier de configuration introuvable: {args.config}")
            return
        
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                per_slide_config = json.load(f)
            print(f"✅ Configuration personnalisée chargée depuis: {args.config}")
            
            # Check if config has layers
            if 'slides' in per_slide_config:
                for slide_cfg in per_slide_config['slides']:
                    if 'layers' in slide_cfg:
                        has_layers_config = True
                        break
            elif 'layers' in per_slide_config:
                # Single scene config without 'slides' wrapper
                has_layers_config = True
        except Exception as e:
            print(f"❌ Erreur lors de la lecture du fichier de configuration: {e}")
            return
    
    # Configure custom save_path if specified
    global save_path
    custom_save_path = None
    
    # Priority 1: CLI argument
    if args.output_dir:
        custom_save_path = args.output_dir
    # Priority 2: Configuration file
    elif per_slide_config and 'save_path' in per_slide_config:
        custom_save_path = per_slide_config['save_path']
    
    # Apply custom save_path if provided
    if custom_save_path:
        # Handle both absolute and relative paths
        if os.path.isabs(custom_save_path):
            save_path = custom_save_path
        else:
            save_path = os.path.join(base_path, custom_save_path)
        
        # Create directory if it doesn't exist
        os.makedirs(save_path, exist_ok=True)
        print(f"📁 Répertoire de sauvegarde personnalisé: {save_path}")
    
    # Check if we should use the new whiteboard export with camera positioning
    use_whiteboard_export = False
    use_layered_whiteboard = False
    if has_layers_config and per_slide_config:
        # Check if this is a single scene (not slides)
        if 'layers' in per_slide_config and 'slides' not in per_slide_config:
            # Check if any layer is a shape with path_config (needs path_follow animation)
            # OR if any layer uses eraser mode (needs advanced eraser logic)
            has_complex_features = False
            for layer in per_slide_config.get('layers', []):
                if (layer.get('type') == 'shape' and layer.get('path_config') is not None) or \
                   layer.get('mode') in ['eraser', 'eraser_smart', 'eraser_coloring']:
                    has_complex_features = True
                    break
            
            if has_complex_features:
                # Use draw_layered_whiteboard_animations which supports path_follow, is_closed, and eraser
                use_layered_whiteboard = True
                print("🎨 Detected scene with complex features (path_config or eraser) - using layered whiteboard")
            else:
                # Use simple whiteboard export for other cases
                use_whiteboard_export = True
                print("🎨 Detected single scene with layers - using whiteboard video export")

    # --- Mode de génération vidéo ---
    # If config has layers, images are optional
    if not args.image_paths or len(args.image_paths) == 0:
        # Check if config file has layers - if so, that's OK
        if not has_layers_config:
            parser.print_help()
            print("\n❌ ERREUR: Au moins un chemin d'image est requis.")
            return
        # Config file with layers exists, proceed without images
        valid_images = []
    else:
        # Vérifier que les images existent
        valid_images = []
        for img_path in args.image_paths:
            if os.path.exists(img_path):
                valid_images.append(img_path)
            else:
                print(f"⚠️ Avertissement: Image ignorée (introuvable): {img_path}")
        
        if not valid_images and not has_layers_config:
            print("❌ Erreur: Aucune image valide fournie.")
            return

    print("\n" + "="*50)
    print("🎬 Lancement de l'animation Whiteboard")
    if len(valid_images) == 1:
        print(f"Image source: {valid_images[0]}")
    else:
        print(f"Images sources: {len(valid_images)} image(s)")
        for i, img in enumerate(valid_images, 1):
            print(f"  {i}. {os.path.basename(img)}")
    print(f"Paramètres: Split={args.split_len}, FPS={args.frame_rate}, Skip={args.skip_rate}")
    print(f"Mode d'animation: {args.mode}")
    if args.mode == 'coloriage' or args.mode == 'path_follow_then_color':
        print(f"Pattern de coloriage: {args.coloriage_pattern}")
    print(f"Ratio d'aspect: {args.aspect_ratio}, Qualité (CRF): {args.quality}")
    if args.watermark:
        print(f"Filigrane: {args.watermark} ({args.watermark_position}, opacité: {args.watermark_opacity})")
    if per_slide_config:
        print("🔧 Configuration personnalisée par slide activée")
    print("="*50)

    # Traitement unique ou multiple
    if use_whiteboard_export:
        # Use new whiteboard export with camera positioning
        print("\n🎬 Using whiteboard video export with camera positioning...")
        
        # Get scene configuration
        scene_width = per_slide_config.get('scene_width', 1920)
        scene_height = per_slide_config.get('scene_height', 1080)
        background = per_slide_config.get('background', '#FFFFFF')
        
        # Get camera config
        camera_config = None
        if 'sceneCameras' in per_slide_config:
            for cam in per_slide_config['sceneCameras']:
                if cam.get('isDefault', False):
                    camera_config = cam
                    break
            if camera_config is None and per_slide_config['sceneCameras']:
                camera_config = per_slide_config['sceneCameras'][0]
        
        # Set output path
        output_path = os.path.join(save_path, f"whiteboard_scene_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
        
        # Call whiteboard export
        result = export_scene_to_whiteboard_video(
            per_slide_config,
            output_path,
            fps=args.frame_rate,
            camera_config=camera_config,
            scene_width=scene_width,
            scene_height=scene_height,
            background=background,
            base_path=base_path,
            crf=args.quality,
            show_hand=True,
            final_hold_duration=args.duration
        )
        
        if result['success']:
            print(f"\n✅ SUCCÈS! Vidéo whiteboard créée: {result['output_path']}")
            print(f"   Durée: {result['duration']:.1f}s")
            print(f"   Résolution: {result['resolution']}")
            print(f"   Frames: {result['frames']}")
        else:
            print(f"\n❌ ÉCHEC: {result.get('error', 'Erreur inconnue')}")
        
    elif use_layered_whiteboard:
        # Use layered whiteboard animation for shapes with path_config (supports is_closed)
        print("\n🎬 Using layered whiteboard with path_follow animation...")
        
        # Get scene configuration
        scene_width = per_slide_config.get('scene_width', 1920)
        scene_height = per_slide_config.get('scene_height', 1080)
        background = per_slide_config.get('background', '#FFFFFF')
        
        # Set output path
        output_path = os.path.join(save_path, f"whiteboard_scene_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
        
        # Create blank canvas
        canvas = np.ones((scene_height, scene_width, 3), dtype=np.uint8) * 255
        canvas_thresh = np.ones((scene_height, scene_width), dtype=np.uint8) * 255
        
        # Initialize variables using AllVariables class
        variables = AllVariables(
            frame_rate=args.frame_rate,
            resize_wd=scene_width,
            resize_ht=scene_height,
            split_len=args.split_len,
            object_skip_rate=args.skip_rate,
            bg_object_skip_rate=args.bg_skip_rate,
            end_gray_img_duration_in_sec=args.duration,
            export_json=args.export_json,
            watermark_path=args.watermark,
            watermark_position=args.watermark_position,
            watermark_opacity=args.watermark_opacity,
            watermark_scale=args.watermark_scale,
            enable_audio=not args.no_audio, # Default to enabled unless --no-audio
            fast_mode=args.fast
        )
        
        # Apply fast mode settings if enabled
        if args.fast:
            print("🚀 Mode rendu ultra-rapide activé!")
            # Reduce frame rate
            variables.frame_rate = 15
            # Increase skip rate (faster drawing)
            variables.object_skip_rate = max(1, variables.object_skip_rate * 2)
            # Disable audio in fast mode
            variables.enable_audio = False
            print(f"   - Résolution: {variables.resize_wd}x{variables.resize_ht}")
            print(f"   - FPS: {variables.frame_rate}")
            print(f"   - Skip rate: {variables.object_skip_rate}")
            print(f"   - Audio: Désactivé")
            
        # Explicit no-audio flag overrides everything
        if args.no_audio:
            variables.enable_audio = False
            print("🔇 Audio désactivé par l'utilisateur")
        
        # Set additional attributes
        variables.img = canvas.copy()
        variables.img_thresh = canvas_thresh
        variables.drawn_frame = canvas.copy()
        variables.frames_written = 0
        
        if args.export_json:
            variables.animation_data = {'frames_written': []}
        
        # Use global hand paths (defined at top of file)
        # hand_path and hand_mask_path are already defined as globals
        
        # Call layered whiteboard animations
        draw_layered_whiteboard_animations(
            per_slide_config.get('layers', []),
            hand_path,
            hand_mask_path,
            output_path,
            variables,
            base_path=base_path,
            slide_config=per_slide_config
        )
        
        print(f"\n✅ SUCCÈS! Vidéo whiteboard créée: {output_path}")
        
    elif len(valid_images) == 1 and not has_layers_config:
        # Une seule image sans configuration de couches - utiliser l'ancienne méthode
        def final_callback_cli(result):
            """Fonction de rappel appelée à la fin de la génération."""
            if result["status"]:
                print(f"\n✅ SUCCÈS! Vidéo enregistrée sous: {result['message']}")
                if "json_path" in result:
                    print(f"✅ Données d'animation exportées: {result['json_path']}")
                
                # Export to additional formats if requested
                if args.export_formats:
                    exported = export_additional_formats(result['message'], args.export_formats, args.frame_rate)
                    if exported:
                        print(f"\n📦 Formats supplémentaires exportés:")
                        for fmt, path in exported.items():
                            print(f"  • {fmt}: {path}")
            else:
                print(f"\n❌ ÉCHEC de la génération vidéo. Message: {result['message']}")

        # Appel de la fonction synchrone pour la CLI
        initiate_sketch_sync(
            valid_images[0],
            args.split_len,
            args.frame_rate,
            args.skip_rate,
            args.bg_skip_rate,
            args.duration,
            final_callback_cli,
            save_path_param=save_path,
            export_json=args.export_json,
            aspect_ratio=args.aspect_ratio,
            crf=args.quality,
            watermark_path=args.watermark,
            watermark_position=args.watermark_position,
            watermark_opacity=args.watermark_opacity,
            watermark_scale=args.watermark_scale,
            mode=args.mode,
            coloriage_pattern=args.coloriage_pattern,
            fast_mode=args.fast,
            enable_audio=not args.no_audio
        )
    else:
        # Plusieurs images - utiliser la nouvelle méthode
        result = process_multiple_images(
            valid_images,
            args.split_len,
            args.frame_rate,
            args.skip_rate,
            args.bg_skip_rate,
            args.duration,
            export_json=args.export_json,
            transition=args.transition,
            transition_duration=args.transition_duration,
            per_slide_config=per_slide_config,
            aspect_ratio=args.aspect_ratio,
            crf=args.quality,
            watermark_path=args.watermark,
            watermark_position=args.watermark_position,
            watermark_opacity=args.watermark_opacity,
            watermark_scale=args.watermark_scale,
            audio_config=args.audio_config,
            background_music=args.background_music,
            music_volume=args.music_volume,
            music_fade_in=args.music_fade_in,
            music_fade_out=args.music_fade_out,
            enable_typewriter_sound=args.enable_typewriter_sound,
            enable_drawing_sound=args.enable_drawing_sound,
            save_path_param=save_path,
            from_scene=args.from_scene,
            to_scene=args.to_scene,
            fast_mode=args.fast,
            enable_audio=not args.no_audio
        )
        
        print("\n" + "="*60)
        if result["status"]:
            print("✅ SUCCÈS!")
            print(f"📊 Images traitées: {result.get('images_processed', 0)}")
            print(f"🎬 Vidéos générées: {result.get('videos_generated', 0)}")
            
            if "individual_videos" in result:
                print("\n📹 Vidéos individuelles (la concaténation a échoué):")
                for video in result["individual_videos"]:
                    print(f"  • {video}")
                    
                    # Export to additional formats if requested
                    if args.export_formats:
                        exported = export_additional_formats(video, args.export_formats, args.frame_rate)
                        if exported:
                            print(f"     📦 Formats supplémentaires exportés:")
                            for fmt, path in exported.items():
                                print(f"        • {fmt}: {path}")
            else:
                print(f"\n🎥 Vidéo finale: {result['message']}")
                
                # Export to additional formats if requested
                if args.export_formats:
                    exported = export_additional_formats(result['message'], args.export_formats, args.frame_rate)
                    if exported:
                        print(f"\n📦 Formats supplémentaires exportés:")
                        for fmt, path in exported.items():
                            print(f"  • {fmt}: {path}")
            
            if "json_paths" in result:
                print(f"\n📄 Données d'animation exportées ({len(result['json_paths'])} fichier(s)):")
                for json_path in result["json_paths"]:
                    print(f"  • {json_path}")
            elif "json_path" in result:
                print(f"\n📄 Données d'animation exportées: {result['json_path']}")
        else:
            print("❌ ÉCHEC!")
            print(f"Message: {result['message']}")
        print("="*60 + "\n")

if __name__ == '__main__':
    main()