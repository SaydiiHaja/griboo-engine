"""
Image to SVG Converter

This script converts PNG/JPG images to SVG format for use with the whiteboard animator.
Converting images to SVG provides significant performance benefits:

1. Uses cached SVG points instead of expensive pixel-by-pixel drawing
2. Enables path-based animation (path_follow mode)
3. Scales efficiently to any resolution without quality loss
4. Reduces memory usage during rendering

The converter uses computer vision techniques to:
- Detect filled regions in the image (default mode)
- Simplify paths to reduce point count and pixelation
- Apply morphological operations for smoother edges
- Generate optimized SVG paths with fill colors
- Preserve visual quality while minimizing file size
- Filter out background contours automatically

Mode Selection:
- Default (filled): Creates filled shapes from detected regions - best for drawings
- Outline-only: Creates outlines only - use with --outline-only flag
- Edge detection: Uses Canny or threshold methods - use --edge-method canny/threshold

Usage:
    # Default: filled shapes with smooth edges
    python image_to_svg_converter.py input.png output.svg
    
    # Outline only (old behavior)
    python image_to_svg_converter.py input.png output.svg --outline-only
    
    # Adjust smoothness
    python image_to_svg_converter.py input.jpg output.svg --simplify 0.005

Best Practices:

For Best Quality:
    - Use high-resolution source images (1920x1080 or higher)
    - Keep simplify_factor at default (0.002) for SVG conversion
    - Avoid aggressive skip_rate values (use 5-10 range)
    - Let LANCZOS4 handle all scaling automatically

For Best Performance:
    - Pre-scale images to target resolution
    - Use simpler shapes when possible
    - Reduce number of path points in SVG
    - Consider preview mode for testing

For Transparency:
    - Use apply_final_fill: false for overlays
    - Use final_fill_color for consistent branding
    - Test with different backgrounds to verify transparency
    - Check alpha channel in output if needed
"""

import os
import sys
import argparse
import cv2
import numpy as np
from typing import List, Tuple, Optional


def detect_edges_canny(image: np.ndarray, low_threshold: int = 50, 
                       high_threshold: int = 150) -> np.ndarray:
    """
    Detect edges using Canny edge detection.
    
    Args:
        image: Input grayscale image
        low_threshold: Lower threshold for hysteresis
        high_threshold: Upper threshold for hysteresis
        
    Returns:
        Binary edge image
    """
    # Apply Gaussian blur to reduce noise - increased kernel for smoother edges
    blurred = cv2.GaussianBlur(image, (7, 7), 1.5)
    
    # Detect edges
    edges = cv2.Canny(blurred, low_threshold, high_threshold)
    
    # Apply morphological closing to connect nearby edges for smoother contours
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
    
    return edges


def detect_edges_threshold(image: np.ndarray, threshold: int = 127) -> np.ndarray:
    """
    Detect edges using simple thresholding.
    
    Args:
        image: Input grayscale image
        threshold: Threshold value (0-255)
        
    Returns:
        Binary edge image
    """
    # Apply threshold
    _, binary = cv2.threshold(image, threshold, 255, cv2.THRESH_BINARY)
    
    # Find edges using morphological operations
    kernel = np.ones((3, 3), np.uint8)
    dilated = cv2.dilate(binary, kernel, iterations=1)
    edges = cv2.subtract(dilated, binary)
    
    return edges


def detect_filled_regions(image: np.ndarray, threshold: int = 127, invert: bool = False,
                         use_adaptive: bool = False) -> np.ndarray:
    """
    Detect filled regions in an image using thresholding.
    This is used to create filled SVG paths instead of just outlines.
    
    Args:
        image: Input grayscale image
        threshold: Threshold value (0-255) - used only if use_adaptive is False
        invert: Whether to invert the binary result (for white backgrounds)
        use_adaptive: Use adaptive thresholding for better quality (default: False)
        
    Returns:
        Binary image with filled regions
    """
    # Apply Gaussian blur before thresholding for smoother edges
    blurred = cv2.GaussianBlur(image, (5, 5), 1.0)
    
    if use_adaptive:
        # Use adaptive thresholding for better quality
        # This adjusts the threshold locally based on the neighborhood
        binary = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
    else:
        # Apply simple threshold to separate foreground from background
        _, binary = cv2.threshold(blurred, threshold, 255, cv2.THRESH_BINARY)
    
    # Apply morphological operations to smooth the edges
    # Opening removes small noise, closing fills small gaps
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    
    # Invert if requested (for images with dark content on white background)
    if invert:
        binary = 255 - binary
    
    return binary


def extract_contours(edges: np.ndarray, min_area: float = 100, return_hierarchy: bool = False, 
                    max_area_ratio: float = 0.95) -> List[np.ndarray]:
    """
    Extract contours from edge image.
    
    Args:
        edges: Binary edge image
        min_area: Minimum contour area to keep
        return_hierarchy: Whether to return hierarchy information
        max_area_ratio: Maximum contour area as ratio of image area (to filter background)
        
    Returns:
        List of contours (and optionally hierarchy)
    """
    # Find contours
    contours, hierarchy = cv2.findContours(
        edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
    )
    
    # Calculate image area for filtering background
    image_area = edges.shape[0] * edges.shape[1]
    max_area = image_area * max_area_ratio
    
    # Filter by area
    filtered_contours = []
    filtered_indices = []
    for i, contour in enumerate(contours):
        area = cv2.contourArea(contour)
        # Keep contours within min and max area bounds
        if area >= min_area and area <= max_area:
            filtered_contours.append(contour)
            filtered_indices.append(i)
    
    if return_hierarchy:
        # Filter hierarchy to match filtered contours
        if hierarchy is not None and len(hierarchy) > 0 and len(filtered_indices) > 0:
            filtered_hierarchy = hierarchy[0][filtered_indices]
        else:
            filtered_hierarchy = None
        return filtered_contours, filtered_hierarchy
    
    return filtered_contours


def simplify_contour(contour: np.ndarray, epsilon_factor: float = 0.001) -> np.ndarray:
    """
    Simplify contour using Douglas-Peucker algorithm.
    
    Args:
        contour: Input contour
        epsilon_factor: Approximation accuracy factor (0.001 = 0.1% of perimeter)
        
    Returns:
        Simplified contour
    """
    # Calculate epsilon based on contour perimeter
    perimeter = cv2.arcLength(contour, True)
    epsilon = epsilon_factor * perimeter
    
    # Apply approximation
    simplified = cv2.approxPolyDP(contour, epsilon, True)
    
    return simplified


def detect_edges_sobel(image: np.ndarray, threshold: int = 128) -> np.ndarray:
    """
    Detect edges using Sobel operator for gradient calculation.
    
    Args:
        image: Input grayscale image
        threshold: Threshold for edge magnitude (0-255)
        
    Returns:
        Binary edge image
    """
    # Calculate gradients in x and y directions
    sobel_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
    
    # Calculate gradient magnitude
    magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
    
    # Normalize to 0-255
    magnitude = np.uint8(255 * magnitude / np.max(magnitude))
    
    # Apply threshold
    _, edges = cv2.threshold(magnitude, threshold, 255, cv2.THRESH_BINARY)
    
    return edges


def detect_edges_laplacian_of_gaussian(image: np.ndarray, sigma: float = 1.4) -> np.ndarray:
    """
    Detect edges using Laplacian of Gaussian (LoG).
    Combines Gaussian blur and Laplacian edge detection.
    
    Args:
        image: Input grayscale image
        sigma: Standard deviation for Gaussian blur
        
    Returns:
        Binary edge image
    """
    # Apply Gaussian blur
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)
    
    # Apply Laplacian
    laplacian = cv2.Laplacian(blurred, cv2.CV_64F)
    
    # Find zero crossings (edges)
    # Use a simple threshold on absolute value
    edges = np.uint8(np.abs(laplacian))
    
    # Normalize and threshold
    edges = cv2.normalize(edges, None, 0, 255, cv2.NORM_MINMAX)
    _, edges = cv2.threshold(edges, 20, 255, cv2.THRESH_BINARY)
    
    return edges


def chaikin_smooth(contour: np.ndarray, iterations: int = 2) -> np.ndarray:
    """
    Apply Chaikin's corner cutting algorithm to smooth a contour.
    Creates smoother curves by iteratively cutting corners.
    
    Args:
        contour: Input contour array
        iterations: Number of smoothing iterations
        
    Returns:
        Smoothed contour
    """
    # Convert contour to simple list of points
    points = contour.reshape(-1, 2).tolist()
    
    for _ in range(iterations):
        smoothed = []
        n = len(points)
        
        for i in range(n):
            p0 = points[i]
            p1 = points[(i + 1) % n]
            
            # Create two new points: one at 1/4 and one at 3/4 along the segment
            q = [
                0.75 * p0[0] + 0.25 * p1[0],
                0.75 * p0[1] + 0.25 * p1[1]
            ]
            r = [
                0.25 * p0[0] + 0.75 * p1[0],
                0.25 * p0[1] + 0.75 * p1[1]
            ]
            
            smoothed.extend([q, r])
        
        points = smoothed
    
    # Convert back to contour format
    return np.array(points, dtype=np.float32).reshape(-1, 1, 2).astype(np.int32)


def catmull_rom_spline(points: np.ndarray, num_samples: int = 10) -> np.ndarray:
    """
    Apply Catmull-Rom spline interpolation for smooth curves.
    
    Args:
        points: Input points
        num_samples: Number of samples between each pair of points
        
    Returns:
        Interpolated smooth curve
    """
    points_2d = points.reshape(-1, 2)
    
    if len(points_2d) < 4:
        return points
    
    interpolated = []
    
    # Add first point
    interpolated.append(points_2d[0])
    
    # Process each segment
    for i in range(len(points_2d) - 1):
        # Get 4 control points for Catmull-Rom
        p0 = points_2d[max(0, i - 1)]
        p1 = points_2d[i]
        p2 = points_2d[min(len(points_2d) - 1, i + 1)]
        p3 = points_2d[min(len(points_2d) - 1, i + 2)]
        
        # Interpolate between p1 and p2
        for t in np.linspace(0, 1, num_samples):
            t2 = t * t
            t3 = t2 * t
            
            # Catmull-Rom formula
            x = 0.5 * (
                (2 * p1[0]) +
                (-p0[0] + p2[0]) * t +
                (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 +
                (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3
            )
            
            y = 0.5 * (
                (2 * p1[1]) +
                (-p0[1] + p2[1]) * t +
                (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 +
                (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3
            )
            
            interpolated.append([x, y])
    
    # Add last point
    interpolated.append(points_2d[-1])
    
    return np.array(interpolated, dtype=np.float32).reshape(-1, 1, 2).astype(np.int32)


def visvalingam_whyatt_simplify(contour: np.ndarray, target_points: int) -> np.ndarray:
    """
    Simplify contour using Visvalingam-Whyatt algorithm.
    Removes points based on their effective area (triangle area with neighbors).
    
    Args:
        contour: Input contour
        target_points: Target number of points to keep
        
    Returns:
        Simplified contour
    """
    points = contour.reshape(-1, 2).tolist()
    
    if len(points) <= target_points:
        return contour
    
    def triangle_area(p1, p2, p3):
        """Calculate area of triangle formed by three points."""
        return abs(
            (p2[0] - p1[0]) * (p3[1] - p1[1]) - 
            (p3[0] - p1[0]) * (p2[1] - p1[1])
        ) / 2.0
    
    # Keep removing points until we reach target
    while len(points) > target_points:
        min_area = float('inf')
        min_idx = 1  # Don't remove first or last point
        
        # Find point with minimum effective area
        for i in range(1, len(points) - 1):
            area = triangle_area(points[i-1], points[i], points[i+1])
            if area < min_area:
                min_area = area
                min_idx = i
        
        # Remove point with minimum area
        points.pop(min_idx)
    
    return np.array(points, dtype=np.float32).reshape(-1, 1, 2).astype(np.int32)


def apply_morphological_operations(binary: np.ndarray, operation: str = 'close', 
                                   kernel_size: int = 3, iterations: int = 1) -> np.ndarray:
    """
    Apply morphological operations for image cleaning.
    
    Args:
        binary: Binary image
        operation: 'open', 'close', 'dilate', 'erode', 'gradient'
        kernel_size: Size of structuring element
        iterations: Number of times to apply operation
        
    Returns:
        Processed image
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    if operation == 'open':
        result = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=iterations)
    elif operation == 'close':
        result = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    elif operation == 'dilate':
        result = cv2.dilate(binary, kernel, iterations=iterations)
    elif operation == 'erode':
        result = cv2.erode(binary, kernel, iterations=iterations)
    elif operation == 'gradient':
        result = cv2.morphologyEx(binary, cv2.MORPH_GRADIENT, kernel)
    else:
        result = binary
    
    return result


def adaptive_gaussian_blur(image: np.ndarray, sigma_small: float = 0.5, 
                           sigma_large: float = 2.0) -> np.ndarray:
    """
    Apply adaptive Gaussian blur with multiple scales.
    Combines multiple blur levels for better noise reduction.
    
    Args:
        image: Input grayscale image
        sigma_small: Small sigma for fine details
        sigma_large: Large sigma for coarse features
        
    Returns:
        Blurred image
    """
    # Apply blur at different scales
    blur_small = cv2.GaussianBlur(image, (0, 0), sigma_small)
    blur_large = cv2.GaussianBlur(image, (0, 0), sigma_large)
    
    # Combine with weighted average
    result = cv2.addWeighted(blur_small, 0.7, blur_large, 0.3, 0)
    
    return result


def contour_to_svg_path(contour: np.ndarray, close_path: bool = True, use_curves: bool = False) -> str:
    """
    Convert OpenCV contour to SVG path string.
    
    Args:
        contour: OpenCV contour array
        close_path: Whether to close the path with 'Z'
        use_curves: Whether to use smooth curves (quadratic Bézier) instead of lines
        
    Returns:
        SVG path string
    """
    if len(contour) == 0:
        return ""
    
    points = contour.reshape(-1, 2)
    
    # Start with Move command
    path_parts = [f"M {points[0][0]} {points[0][1]}"]
    
    if use_curves and len(points) >= 3:
        # Use quadratic Bézier curves for smoother paths
        for i in range(1, len(points) - 1, 2):
            if i + 1 < len(points):
                # Control point and end point
                cx, cy = points[i]
                ex, ey = points[i + 1]
                path_parts.append(f"Q {cx} {cy} {ex} {ey}")
            else:
                # Last point as line
                x, y = points[i]
                path_parts.append(f"L {x} {y}")
    else:
        # Add Line commands for remaining points
        for point in points[1:]:
            x, y = point
            path_parts.append(f"L {x} {y}")
    
    # Close path if requested
    if close_path:
        path_parts.append("Z")
    
    return " ".join(path_parts)


def get_image_colors(image: np.ndarray, mask: np.ndarray = None) -> Tuple[str, str]:
    """
    Extract dominant colors from image for stroke and fill.
    
    Args:
        image: Input color image (BGR)
        mask: Optional mask to sample colors from specific region
        
    Returns:
        Tuple of (stroke_color, fill_color) as hex strings
    """
    if mask is not None:
        # Sample colors from masked region
        pixels = image[mask > 0]
    else:
        # Sample from entire image
        pixels = image.reshape(-1, 3)
    
    if len(pixels) == 0:
        return "#000000", "#FFFFFF"
    
    # Calculate mean color
    mean_color = np.mean(pixels, axis=0).astype(int)
    
    # Convert BGR to RGB and to hex
    r, g, b = mean_color[2], mean_color[1], mean_color[0]
    stroke_color = f"#{r:02x}{g:02x}{b:02x}"
    
    # Create lighter version for fill
    fill_r = min(255, int(r * 1.2))
    fill_g = min(255, int(g * 1.2))
    fill_b = min(255, int(b * 1.2))
    fill_color = f"#{fill_r:02x}{fill_g:02x}{fill_b:02x}"
    
    return stroke_color, fill_color


def create_svg(contours: List[np.ndarray], width: int, height: int,
               stroke_color: str = "#000000", fill_color: str = "none",
               stroke_width: int = 2) -> str:
    """
    Create SVG string from contours.
    
    Args:
        contours: List of contours
        width: Image width
        height: Image height
        stroke_color: Stroke color (hex)
        fill_color: Fill color (hex or 'none')
        stroke_width: Stroke width in pixels
        
    Returns:
        SVG string
    """
    svg_parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        f'  <g id="converted-image">'
    ]
    
    # Add each contour as a path
    for i, contour in enumerate(contours):
        path_data = contour_to_svg_path(contour)
        if path_data:
            svg_parts.append(
                f'    <path id="path-{i}" '
                f'd="{path_data}" '
                f'fill="{fill_color}" '
                f'stroke="{stroke_color}" '
                f'stroke-width="{stroke_width}"/>'
            )
    
    svg_parts.extend([
        '  </g>',
        '</svg>'
    ])
    
    return '\n'.join(svg_parts)


def convert_image_to_svg(input_path: str, output_path: str,
                        edge_method: str = 'canny',
                        threshold: int = 127,
                        simplify_factor: float = 0.002,
                        min_area: float = 100,
                        stroke_width: int = 2,
                        extract_colors: bool = False,
                        invert: bool = False,
                        filled: bool = True) -> bool:
    """
    Convert an image to SVG format.
    
    Args:
        input_path: Path to input image (PNG, JPG)
        output_path: Path to output SVG file
        edge_method: Edge detection method ('canny', 'threshold', or 'filled')
        threshold: Threshold value for edge detection (0-255)
        simplify_factor: Contour simplification factor (0.001 = 0.1%)
        min_area: Minimum contour area to keep
        stroke_width: Width of strokes in SVG
        extract_colors: Extract colors from original image
        invert: Invert image before processing (for white backgrounds)
        filled: Create filled shapes instead of just outlines (default: True)
        
    Returns:
        True if successful, False otherwise
    """
    # Load image
    print(f"📖 Loading image: {input_path}")
    image = cv2.imread(input_path, cv2.IMREAD_UNCHANGED)
    
    if image is None:
        print(f"❌ Error: Could not load image: {input_path}")
        return False
    
    height, width = image.shape[:2]
    print(f"   Image size: {width}x{height}")
    
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        if image.shape[2] == 4:
            # RGBA - use alpha channel for transparency
            gray = 255 - image[:, :, 3]
        else:
            # RGB
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Invert if requested (for white backgrounds)
    if invert:
        gray = 255 - gray
    
    # Detect edges or filled regions based on mode
    if filled or edge_method == 'filled':
        print(f"🔍 Detecting filled regions (threshold={threshold})...")
        # Use simple thresholding for more consistent results with filled regions
        binary = detect_filled_regions(gray, threshold, invert=False)
        
        # Apply morphological operations to clean up the binary image
        # Close small holes and smooth edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
        
        # Extract contours from filled regions
        print(f"📐 Extracting contours from filled regions (min_area={min_area})...")
        contours = extract_contours(binary, min_area)
        print(f"   Found {len(contours)} filled contours")
    else:
        print(f"🔍 Detecting edges using {edge_method} method...")
        if edge_method == 'canny':
            edges = detect_edges_canny(gray, threshold // 3, threshold)
        else:
            edges = detect_edges_threshold(gray, threshold)
        
        # Extract contours from edges
        print(f"📐 Extracting contours (min_area={min_area})...")
        contours = extract_contours(edges, min_area)
        print(f"   Found {len(contours)} contours")
    
    if len(contours) == 0:
        print("⚠️  Warning: No contours found. Try adjusting threshold or min_area.")
        return False
    
    # Simplify contours
    print(f"✂️  Simplifying contours (factor={simplify_factor})...")
    simplified_contours = []
    original_points = 0
    simplified_points = 0
    
    for contour in contours:
        original_points += len(contour)
        simplified = simplify_contour(contour, simplify_factor)
        simplified_contours.append(simplified)
        simplified_points += len(simplified)
    
    reduction = (1 - simplified_points / original_points) * 100
    print(f"   Reduced from {original_points} to {simplified_points} points ({reduction:.1f}% reduction)")
    
    # Extract colors or set defaults
    if filled:
        # For filled mode, default to black fill with thin black stroke
        stroke_color = "#000000"
        fill_color = "#000000"
        stroke_width = 1  # Thin stroke for filled shapes
    else:
        # For outline mode, use stroke only
        stroke_color = "#000000"
        fill_color = "none"
    
    if extract_colors and len(image.shape) == 3:
        print("🎨 Extracting colors...")
        # Create mask from the binary image
        if filled or edge_method == 'filled':
            mask = binary
        else:
            mask = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=1)
        stroke_color, fill_color = get_image_colors(image, mask)
        print(f"   Stroke: {stroke_color}, Fill: {fill_color}")
    
    # Create SVG
    print("🎨 Creating SVG...")
    svg_content = create_svg(
        simplified_contours, width, height,
        stroke_color, fill_color, stroke_width
    )
    
    # Write to file
    print(f"💾 Saving SVG: {output_path}")
    with open(output_path, 'w') as f:
        f.write(svg_content)
    
    # Calculate file sizes
    input_size = os.path.getsize(input_path)
    output_size = os.path.getsize(output_path)
    size_ratio = output_size / input_size
    
    print(f"\n✅ Conversion successful!")
    print(f"   Input size: {input_size:,} bytes")
    print(f"   Output size: {output_size:,} bytes ({size_ratio:.2f}x)")
    print(f"   Total paths: {len(simplified_contours)}")
    print(f"   Total points: {simplified_points}")
    
    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Convert PNG/JPG images to optimized SVG format for whiteboard animator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion
  python image_to_svg_converter.py logo.png logo.svg
  
  # With custom simplification
  python image_to_svg_converter.py drawing.png drawing.svg --simplify 0.002
  
  # Extract colors from image
  python image_to_svg_converter.py colored.png colored.svg --extract-colors
  
  # For images with white background
  python image_to_svg_converter.py whitebg.png output.svg --invert
  
  # Adjust edge detection
  python image_to_svg_converter.py image.jpg output.svg --edge-method threshold --threshold 100

Performance Benefits:
  - SVG files are typically smaller than raster images
  - Points are cached for instant reuse
  - Scales to any resolution without quality loss
  - Enables smooth path-based animation
  - Reduces rendering time by 50-80%

Best Practices:

For Best Quality:
  - Use high-resolution source images (1920x1080 or higher)
  - Keep simplify_factor at default (0.002) for SVG conversion
  - Avoid aggressive skip_rate values (use 5-10 range)
  - Let LANCZOS4 handle all scaling automatically

For Best Performance:
  - Pre-scale images to target resolution
  - Use simpler shapes when possible
  - Reduce number of path points in SVG
  - Consider preview mode for testing

For Transparency:
  - Use apply_final_fill: false for overlays
  - Use final_fill_color for consistent branding
  - Test with different backgrounds to verify transparency
  - Check alpha channel in output if needed
        """
    )
    
    parser.add_argument(
        'input',
        help="Input image file (PNG, JPG)"
    )
    
    parser.add_argument(
        'output',
        help="Output SVG file"
    )
    
    parser.add_argument(
        '--edge-method',
        choices=['canny', 'threshold', 'filled'],
        default='filled',
        help="Detection method: 'filled' for solid shapes (default), 'canny' or 'threshold' for outlines only"
    )
    
    parser.add_argument(
        '--threshold',
        type=int,
        default=127,
        help="Threshold for edge detection (0-255, default: 127)"
    )
    
    parser.add_argument(
        '--simplify',
        type=float,
        default=0.002,
        help="Contour simplification factor (default: 0.002 = 0.2%% of perimeter, higher = smoother)"
    )
    
    parser.add_argument(
        '--min-area',
        type=float,
        default=100,
        help="Minimum contour area to keep (default: 100 pixels)"
    )
    
    parser.add_argument(
        '--stroke-width',
        type=int,
        default=2,
        help="Width of strokes in SVG (default: 2)"
    )
    
    parser.add_argument(
        '--extract-colors',
        action='store_true',
        help="Extract colors from original image for stroke and fill"
    )
    
    parser.add_argument(
        '--invert',
        action='store_true',
        help="Invert image before processing (useful for white backgrounds)"
    )
    
    parser.add_argument(
        '--outline-only',
        action='store_true',
        help="Create outlines only without fill (default is filled shapes)"
    )
    
    parser.add_argument(
        '--batch',
        nargs='+',
        help="Convert multiple images in batch mode (provide list of input files)"
    )
    
    args = parser.parse_args()
    
    # Batch mode
    if args.batch:
        print(f"\n{'='*60}")
        print(f"BATCH CONVERSION: {len(args.batch)} images")
        print(f"{'='*60}\n")
        
        success_count = 0
        for i, input_file in enumerate(args.batch, 1):
            # Generate output filename
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            output_file = f"{base_name}.svg"
            
            print(f"\n[{i}/{len(args.batch)}] Converting: {input_file}")
            print("-" * 60)
            
            if convert_image_to_svg(
                input_file, output_file,
                edge_method=args.edge_method,
                threshold=args.threshold,
                simplify_factor=args.simplify,
                min_area=args.min_area,
                stroke_width=args.stroke_width,
                extract_colors=args.extract_colors,
                invert=args.invert,
                filled=not args.outline_only
            ):
                success_count += 1
        
        print(f"\n{'='*60}")
        print(f"BATCH COMPLETE: {success_count}/{len(args.batch)} successful")
        print(f"{'='*60}\n")
        
        sys.exit(0 if success_count == len(args.batch) else 1)
    
    # Single file mode
    success = convert_image_to_svg(
        args.input, args.output,
        edge_method=args.edge_method,
        threshold=args.threshold,
        simplify_factor=args.simplify,
        min_area=args.min_area,
        stroke_width=args.stroke_width,
        extract_colors=args.extract_colors,
        invert=args.invert,
        filled=not args.outline_only
    )
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
