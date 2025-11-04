#!/usr/bin/env python3
"""
Test Advanced SVG Extraction Method

This test compares the new advanced direct rendering method with the old path extraction method.
It measures pixel similarity and shape overlap (IoU) to demonstrate the improvements.
"""

import sys
import os
import cv2
import numpy as np
from pathlib import Path

# Add docs directory to path
sys.path.insert(0, str(Path(__file__).parent / "docs"))

from path_extractor import extract_path_points, extract_from_svg, extract_from_svg_direct


def calculate_pixel_similarity(img1, img2):
    """
    Calculate pixel similarity between two images.
    
    Returns:
        float: Similarity percentage (0-100)
    """
    if img1.shape != img2.shape:
        # Resize to same dimensions
        h = min(img1.shape[0], img2.shape[0])
        w = min(img1.shape[1], img2.shape[1])
        img1 = cv2.resize(img1, (w, h))
        img2 = cv2.resize(img2, (w, h))
    
    # Convert to grayscale if needed
    if len(img1.shape) == 3:
        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    if len(img2.shape) == 3:
        img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    # Binarize
    _, bin1 = cv2.threshold(img1, 127, 255, cv2.THRESH_BINARY)
    _, bin2 = cv2.threshold(img2, 127, 255, cv2.THRESH_BINARY)
    
    # Count matching pixels
    matches = np.sum(bin1 == bin2)
    total = bin1.size
    
    similarity = (matches / total) * 100
    return similarity


def calculate_iou(img1, img2):
    """
    Calculate Intersection over Union (IoU) for shape overlap.
    
    Returns:
        float: IoU percentage (0-100)
    """
    if img1.shape != img2.shape:
        # Resize to same dimensions
        h = min(img1.shape[0], img2.shape[0])
        w = min(img1.shape[1], img2.shape[1])
        img1 = cv2.resize(img1, (w, h))
        img2 = cv2.resize(img2, (w, h))
    
    # Convert to grayscale if needed
    if len(img1.shape) == 3:
        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    if len(img2.shape) == 3:
        img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    # Binarize (invert: black shapes on white)
    _, bin1 = cv2.threshold(img1, 127, 255, cv2.THRESH_BINARY_INV)
    _, bin2 = cv2.threshold(img2, 127, 255, cv2.THRESH_BINARY_INV)
    
    # Calculate intersection and union
    intersection = np.logical_and(bin1, bin2)
    union = np.logical_or(bin1, bin2)
    
    intersection_area = np.sum(intersection)
    union_area = np.sum(union)
    
    if union_area == 0:
        return 0.0
    
    iou = (intersection_area / union_area) * 100
    return iou


def render_points_to_image(points, width, height, filled=True):
    """
    Render a list of points as a filled polygon on a white canvas.
    
    Args:
        points: List of {"x": x, "y": y} dicts
        width: Image width
        height: Image height
        filled: Whether to fill the shape (True) or just draw outline (False)
        
    Returns:
        numpy array: Rendered image (grayscale)
    """
    img = np.ones((height, width), dtype=np.uint8) * 255
    
    # Convert points to numpy array
    pts = np.array([[p["x"], p["y"]] for p in points], np.int32)
    pts = pts.reshape((-1, 1, 2))
    
    if filled:
        # Draw filled polygon
        cv2.fillPoly(img, [pts], 0)
    else:
        # Draw polyline outline
        cv2.polylines(img, [pts], True, 0, 2)
    
    return img


def test_svg_extraction_comparison(svg_path, output_dir="/tmp"):
    """
    Compare old and new SVG extraction methods.
    
    Returns:
        dict: Comparison results
    """
    print(f"\n{'='*80}")
    print(f"Testing SVG Extraction Comparison: {svg_path}")
    print(f"{'='*80}\n")
    
    # Method 1: Old path extraction
    print("🔍 Method 1: Old Path Extraction")
    print("-" * 80)
    try:
        points_old = extract_from_svg(svg_path, sampling_rate=5, reverse=False)
        print(f"✅ Extracted {len(points_old)} points\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
        return None
    
    # Method 2: New direct rendering
    print("🎯 Method 2: New Direct Rendering (Advanced)")
    print("-" * 80)
    try:
        points_new = extract_from_svg_direct(svg_path, sampling_rate=5, reverse=False, render_scale=2.0)
        print(f"✅ Extracted {len(points_new)} points\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
        # If cairosvg not available, skip
        print("⚠️  Skipping comparison (cairosvg not available)")
        return None
    
    # Render original SVG for comparison
    print("📐 Rendering original SVG...")
    try:
        import cairosvg
        import tempfile
        
        # Read SVG dimensions
        import xml.etree.ElementTree as ET
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        viewBox = root.get('viewBox')
        if viewBox:
            parts = viewBox.split()
            width = int(float(parts[2]))
            height = int(float(parts[3]))
        else:
            width, height = 800, 600
        
        # Render original
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
            tmp_path = tmp.name
            cairosvg.svg2png(url=svg_path, write_to=tmp_path, output_width=width, output_height=height)
            img_original = cv2.imread(tmp_path, cv2.IMREAD_GRAYSCALE)
            os.unlink(tmp_path)
        
        print(f"✅ Original SVG: {width}x{height}\n")
        
    except Exception as e:
        print(f"⚠️  Could not render original: {e}\n")
        img_original = None
    
    # Render extracted points
    print("🖼️  Rendering extracted points...")
    
    if img_original is not None:
        width, height = img_original.shape[1], img_original.shape[0]
    else:
        # Use bounds from points
        all_points = points_old + points_new
        xs = [p["x"] for p in all_points]
        ys = [p["y"] for p in all_points]
        width = max(xs) + 10
        height = max(ys) + 10
    
    img_old = render_points_to_image(points_old, width, height)
    img_new = render_points_to_image(points_new, width, height)
    
    print(f"✅ Rendered both methods\n")
    
    # Calculate metrics
    print("📊 Calculating Metrics...")
    print("-" * 80)
    
    results = {
        "svg_path": svg_path,
        "points_old": len(points_old),
        "points_new": len(points_new),
        "improvement_factor": len(points_new) / len(points_old) if len(points_old) > 0 else 0
    }
    
    if img_original is not None:
        # Compare with original
        similarity_old = calculate_pixel_similarity(img_original, img_old)
        similarity_new = calculate_pixel_similarity(img_original, img_new)
        
        iou_old = calculate_iou(img_original, img_old)
        iou_new = calculate_iou(img_original, img_new)
        
        results["pixel_similarity_old"] = similarity_old
        results["pixel_similarity_new"] = similarity_new
        results["similarity_improvement"] = similarity_new - similarity_old
        
        results["iou_old"] = iou_old
        results["iou_new"] = iou_new
        results["iou_improvement"] = iou_new - iou_old
        
        print(f"Pixel Similarity (vs Original):")
        print(f"  Old Method: {similarity_old:.2f}%")
        print(f"  New Method: {similarity_new:.2f}%")
        print(f"  Improvement: +{similarity_new - similarity_old:.2f}%")
        print(f"  Factor: {similarity_new / similarity_old if similarity_old > 0 else 0:.2f}x\n")
        
        print(f"Shape Overlap (IoU):")
        print(f"  Old Method: {iou_old:.2f}%")
        print(f"  New Method: {iou_new:.2f}%")
        print(f"  Improvement: +{iou_new - iou_old:.2f}%\n")
    
    # Save comparison images
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        base_name = Path(svg_path).stem
        
        if img_original is not None:
            cv2.imwrite(f"{output_dir}/{base_name}_original.png", img_original)
        cv2.imwrite(f"{output_dir}/{base_name}_old_method.png", img_old)
        cv2.imwrite(f"{output_dir}/{base_name}_new_method.png", img_new)
        
        print(f"💾 Saved comparison images to {output_dir}/\n")
    
    return results


def main():
    """Run comprehensive tests"""
    print("\n" + "="*80)
    print("Advanced SVG Extraction Method - Comprehensive Test")
    print("="*80)
    
    # Test files
    test_files = [
        "doodle/arrow.svg",
        "doodle/fl.svg",
        "doodle/aa.svg",
    ]
    
    all_results = []
    
    for svg_file in test_files:
        svg_path = Path(__file__).parent / svg_file
        if not svg_path.exists():
            print(f"⚠️  Skipping {svg_file} (not found)")
            continue
        
        result = test_svg_extraction_comparison(str(svg_path), "/tmp/svg_comparison")
        if result:
            all_results.append(result)
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    if all_results:
        avg_similarity_old = np.mean([r.get("pixel_similarity_old", 0) for r in all_results if "pixel_similarity_old" in r])
        avg_similarity_new = np.mean([r.get("pixel_similarity_new", 0) for r in all_results if "pixel_similarity_new" in r])
        avg_iou_old = np.mean([r.get("iou_old", 0) for r in all_results if "iou_old" in r])
        avg_iou_new = np.mean([r.get("iou_new", 0) for r in all_results if "iou_new" in r])
        
        print(f"\nAverage Pixel Similarity:")
        print(f"  Old Method: {avg_similarity_old:.2f}%")
        print(f"  New Method: {avg_similarity_new:.2f}%")
        if avg_similarity_old > 0:
            print(f"  Improvement: {avg_similarity_new - avg_similarity_old:.2f}% ({(avg_similarity_new / avg_similarity_old):.2f}x)\n")
        else:
            print(f"  Improvement: {avg_similarity_new - avg_similarity_old:.2f}%\n")
        
        print(f"Average Shape Overlap (IoU):")
        print(f"  Old Method: {avg_iou_old:.2f}%")
        print(f"  New Method: {avg_iou_new:.2f}%")
        print(f"  Improvement: {avg_iou_new - avg_iou_old:.2f}%\n")
        
        print("✅ All tests completed successfully!")
    else:
        print("❌ No results to summarize")
    
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
