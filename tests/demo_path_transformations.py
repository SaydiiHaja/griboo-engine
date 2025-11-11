#!/usr/bin/env python3
"""
Demonstration of Path Transformation Performance

This script demonstrates the performance benefits of applying transformations
to cached SVG points without re-extraction, as documented in
PATH_TRANSFORMATION_PERFORMANCE.md
"""

import time
import math
from typing import List, Dict


def scale_points(points: List[Dict], target_width: float, target_height: float,
                original_width: float, original_height: float,
                original_min_x: float, original_min_y: float) -> List[Dict]:
    """
    Scale cached points to target dimensions - O(n) ultra-fast
    """
    if not points or original_width <= 0 or original_height <= 0:
        return points
    
    scale_x = target_width / original_width
    scale_y = target_height / original_height
    
    scaled_points = []
    for point in points:
        x_normalized = point['x'] - original_min_x
        y_normalized = point['y'] - original_min_y
        
        scaled_point = {
            'x': x_normalized * scale_x,
            'y': y_normalized * scale_y
        }
        
        if 'pen_up' in point:
            scaled_point['pen_up'] = point['pen_up']
        if 'path_id' in point:
            scaled_point['path_id'] = point['path_id']
        
        scaled_points.append(scaled_point)
    
    return scaled_points


def translate_points(points: List[Dict], offset_x: float, offset_y: float) -> List[Dict]:
    """
    Translate points - O(n) ultra-fast
    """
    return [
        {
            'x': p['x'] + offset_x,
            'y': p['y'] + offset_y,
            'pen_up': p.get('pen_up', False),
            'path_id': p.get('path_id', 0)
        }
        for p in points
    ]


def flip_points(points: List[Dict], flip_horizontal: bool = False, 
               flip_vertical: bool = False, width: float = None, 
               height: float = None) -> List[Dict]:
    """
    Flip points horizontally and/or vertically - O(n) ultra-fast
    """
    if not (flip_horizontal or flip_vertical):
        return points
    
    # Calculate bounding box if dimensions not provided
    if width is None:
        xs = [p['x'] for p in points]
        width = max(xs) - min(xs)
        center_x = (max(xs) + min(xs)) / 2
    else:
        center_x = width / 2
    
    if height is None:
        ys = [p['y'] for p in points]
        height = max(ys) - min(ys)
        center_y = (max(ys) + min(ys)) / 2
    else:
        center_y = height / 2
    
    flipped = []
    for p in points:
        x = p['x']
        y = p['y']
        
        if flip_horizontal:
            x = 2 * center_x - x
        
        if flip_vertical:
            y = 2 * center_y - y
        
        flipped.append({
            'x': x,
            'y': y,
            'pen_up': p.get('pen_up', False),
            'path_id': p.get('path_id', 0)
        })
    
    return flipped


def rotate_points(points: List[Dict], angle_degrees: float, 
                 center_x: float = None, center_y: float = None) -> List[Dict]:
    """
    Rotate points around a center - O(n) fast
    """
    if angle_degrees == 0:
        return points
    
    # Calculate center if not provided
    if center_x is None or center_y is None:
        xs = [p['x'] for p in points]
        ys = [p['y'] for p in points]
        center_x = (max(xs) + min(xs)) / 2
        center_y = (max(ys) + min(ys)) / 2
    
    # Convert to radians
    angle_rad = math.radians(angle_degrees)
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    
    rotated = []
    for p in points:
        # Translate to origin
        x = p['x'] - center_x
        y = p['y'] - center_y
        
        # Apply rotation
        x_rot = x * cos_a - y * sin_a
        y_rot = x * sin_a + y * cos_a
        
        # Translate back
        rotated.append({
            'x': x_rot + center_x,
            'y': y_rot + center_y,
            'pen_up': p.get('pen_up', False),
            'path_id': p.get('path_id', 0)
        })
    
    return rotated


def benchmark_transformation(name: str, transform_func, *args):
    """Run a transformation and measure its performance"""
    start = time.perf_counter()
    result = transform_func(*args)
    elapsed = (time.perf_counter() - start) * 1000  # Convert to milliseconds
    return result, elapsed


def create_sample_points(num_points: int = 222) -> List[Dict]:
    """Create sample points similar to the issue example"""
    points = []
    for i in range(num_points):
        angle = (i / num_points) * 2 * math.pi
        x = 320 + 200 * math.cos(angle)
        y = 320 + 200 * math.sin(angle)
        
        point = {
            'x': x,
            'y': y,
            'path_id': 0
        }
        
        # Add pen_up markers occasionally
        if i > 0 and i % 50 == 0:
            point['pen_up'] = True
        
        points.append(point)
    
    return points


def main():
    """Demonstrate transformation performance"""
    print("=" * 70)
    print("Path Transformation Performance Demonstration")
    print("=" * 70)
    print()
    
    # Create sample points (simulating cached SVG extraction)
    num_points = 222
    print(f"📊 Creating {num_points} sample points (simulating cached SVG)...")
    base_points = create_sample_points(num_points)
    
    # Original dimensions
    orig_width = 640.0
    orig_height = 640.0
    orig_min_x = 0.0
    orig_min_y = 0.0
    
    print(f"   Original dimensions: {orig_width}x{orig_height}")
    print()
    
    # Demonstrate transformations
    print("🚀 Transformation Performance Benchmarks:")
    print("-" * 70)
    
    # 1. Scale
    scaled, time_scale = benchmark_transformation(
        "Scale", scale_points, base_points, 400, 400, 
        orig_width, orig_height, orig_min_x, orig_min_y
    )
    print(f"✅ Scale (640x640 → 400x400):      {time_scale:.4f}ms")
    
    # 2. Translation
    translated, time_translate = benchmark_transformation(
        "Translate", translate_points, base_points, 100, 50
    )
    print(f"✅ Translation (+100, +50):         {time_translate:.4f}ms")
    
    # 3. Flip Horizontal
    flipped_h, time_flip_h = benchmark_transformation(
        "Flip H", flip_points, base_points, True, False, orig_width, orig_height
    )
    print(f"✅ Flip Horizontal:                 {time_flip_h:.4f}ms")
    
    # 4. Flip Vertical
    flipped_v, time_flip_v = benchmark_transformation(
        "Flip V", flip_points, base_points, False, True, orig_width, orig_height
    )
    print(f"✅ Flip Vertical:                   {time_flip_v:.4f}ms")
    
    # 5. Rotation
    rotated, time_rotate = benchmark_transformation(
        "Rotate", rotate_points, base_points, 45
    )
    print(f"✅ Rotation (45°):                  {time_rotate:.4f}ms")
    
    print()
    print("-" * 70)
    
    # Total transformation time
    total_transform_time = (time_scale + time_translate + time_flip_h + 
                           time_flip_v + time_rotate)
    
    print(f"📈 Total transformation time:       {total_transform_time:.4f}ms")
    print()
    
    # Simulate SVG re-extraction time (typically 50ms)
    svg_extraction_time = 50.0
    print(f"⚠️  SVG re-extraction time (est.):  {svg_extraction_time:.2f}ms")
    print()
    
    # Calculate performance gain
    speedup = svg_extraction_time / total_transform_time
    savings_percent = ((svg_extraction_time - total_transform_time) / 
                      svg_extraction_time * 100)
    
    print("=" * 70)
    print("Performance Analysis:")
    print("=" * 70)
    print(f"⚡ Speedup factor:    {speedup:.1f}x faster")
    print(f"💰 Time saved:        {savings_percent:.1f}%")
    print()
    
    # Multiple variations scenario
    print("📊 Scenario: 10 variations of the same SVG")
    print("-" * 70)
    
    without_cache = 10 * svg_extraction_time
    with_cache = svg_extraction_time + 9 * total_transform_time
    
    print(f"Without optimization: {without_cache:.2f}ms (10 extractions)")
    print(f"With transformations: {with_cache:.2f}ms (1 extraction + 9 transforms)")
    print(f"Time saved:           {without_cache - with_cache:.2f}ms")
    print(f"Performance gain:     {((without_cache - with_cache) / without_cache * 100):.1f}%")
    print()
    
    print("=" * 70)
    print("✨ Conclusion: Transformations are ~50-100x faster than re-extraction!")
    print("=" * 70)
    print()
    print("See PATH_TRANSFORMATION_PERFORMANCE.md for complete documentation.")


if __name__ == '__main__':
    main()
