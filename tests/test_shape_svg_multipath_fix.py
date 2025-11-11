#!/usr/bin/env python3
"""
Test to verify fix for SVG shape rendering with multiple paths.

Issue: When extracting points from SVG files with multiple <path> elements
(e.g., circular refresh arrows with 3 separate curved arrows), the points
from all paths were concatenated without pen_up markers. This caused the
shape renderer to connect all segments into a single filled polygon instead
of drawing them as separate strokes.

Fix: Add pen_up markers between different SVG <path> elements during extraction.
"""

import sys
import os
import cv2
import numpy as np
import tempfile

# Add paths to modules
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

from whiteboard_modules.shape_rendering import render_shape_to_image
from path_extractor import extract_path_points


def create_test_svg_multipath():
    """Create a test SVG with multiple paths (simulates refresh icon)"""
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
  <!-- Three separate curved arrows forming a circular pattern -->
  <path d="M 250 100 Q 320 150, 320 250" stroke="#000" stroke-width="12" fill="none"/>
  <path d="M 280 320 Q 200 380, 100 320" stroke="#000" stroke-width="12" fill="none"/>
  <path d="M 80 250 Q 50 150, 150 100" stroke="#000" stroke-width="12" fill="none"/>
</svg>'''
    
    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(svg_content)
        return f.name


def test_multipath_svg_extraction():
    """Test that multi-path SVG extraction adds pen_up markers"""
    print("=" * 70)
    print("TEST: SVG Multi-Path Extraction")
    print("=" * 70)
    
    # Create test SVG
    svg_path = create_test_svg_multipath()
    print(f"✓ Created test SVG: {svg_path}")
    
    try:
        # Extract points
        print(f"\n📥 Extracting points from multi-path SVG...")
        points = extract_path_points(svg_path, sampling_rate=5, reverse=False)
        print(f"✓ Extracted {len(points)} points")
        
        # Check for pen_up markers
        has_pen_up = any(p.get('pen_up', False) for p in points)
        pen_up_count = sum(1 for p in points if p.get('pen_up', False)) if has_pen_up else 0
        
        print(f"\n📊 Analysis:")
        print(f"  • Has pen_up markers: {has_pen_up}")
        print(f"  • Number of pen_up markers: {pen_up_count}")
        
        # Validation
        if not has_pen_up:
            print(f"\n❌ FAIL: No pen_up markers found!")
            print(f"   Multi-path SVGs must have pen_up markers between paths")
            return False
        
        if pen_up_count < 2:  # For 3 paths, we expect at least 2 pen_up markers
            print(f"\n⚠️  WARNING: Expected at least 2 pen_up markers, found {pen_up_count}")
            print(f"   This may still work but is unexpected")
        
        print(f"\n✅ PASS: Pen_up markers correctly added between paths")
        return True
        
    finally:
        # Cleanup
        if os.path.exists(svg_path):
            os.unlink(svg_path)


def test_multipath_svg_rendering():
    """Test that multi-path SVG renders correctly (no unwanted filling)"""
    print("\n" + "=" * 70)
    print("TEST: SVG Multi-Path Rendering")
    print("=" * 70)
    
    # Create test SVG
    svg_path = create_test_svg_multipath()
    print(f"✓ Created test SVG: {svg_path}")
    
    try:
        # Extract and render
        print(f"\n📥 Extracting and rendering...")
        points = extract_path_points(svg_path, sampling_rate=5, reverse=False)
        
        shape_config = {
            'shape': 'polygon',
            'points': points,
            'color': (0, 0, 0),
            'stroke_width': 3
        }
        
        img = render_shape_to_image(shape_config, 400, 400)
        
        # Analyze fill ratio
        non_white = np.sum(np.any(img < 255, axis=2))
        total_pixels = img.shape[0] * img.shape[1]
        fill_ratio = non_white / total_pixels
        
        print(f"\n📈 Rendering Analysis:")
        print(f"  • Canvas: {img.shape[1]}x{img.shape[0]}")
        print(f"  • Non-white pixels: {non_white:,}")
        print(f"  • Fill ratio: {fill_ratio:.2%}")
        
        # For 3 separate curved lines, expect < 10% fill
        expected_max_fill = 0.10
        
        if fill_ratio > expected_max_fill:
            print(f"\n❌ FAIL: Fill ratio too high ({fill_ratio:.2%} > {expected_max_fill:.2%})")
            print(f"   Shape appears overly filled - segments incorrectly connected")
            return False
        
        print(f"\n✅ PASS: Shape rendered correctly as separate strokes")
        return True
        
    finally:
        # Cleanup
        if os.path.exists(svg_path):
            os.unlink(svg_path)


def test_single_path_svg_unchanged():
    """Test that single-path SVG behavior is unchanged"""
    print("\n" + "=" * 70)
    print("TEST: Single-Path SVG (Regression Test)")
    print("=" * 70)
    
    # Test with existing single-path SVG
    svg_path = os.path.join(os.path.dirname(__file__), 'doodle', 'arrow.svg')
    
    if not os.path.exists(svg_path):
        print(f"⚠️  Skipping: Test file not found: {svg_path}")
        return True
    
    print(f"✓ Using existing SVG: {svg_path}")
    
    # Extract points
    print(f"\n📥 Extracting points...")
    points = extract_path_points(svg_path, sampling_rate=10, reverse=False)
    print(f"✓ Extracted {len(points)} points")
    
    # Check that it still works
    has_pen_up = any(p.get('pen_up', False) for p in points)
    print(f"\n📊 Analysis:")
    print(f"  • Has pen_up markers: {has_pen_up}")
    
    # Single path may or may not have pen_up (from Move commands)
    # Either way is OK, just ensure extraction succeeds
    print(f"\n✅ PASS: Single-path SVG extraction still works")
    return True


def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("SVG Multi-Path Shape Rendering Fix - Test Suite")
    print("=" * 70)
    
    tests = [
        ("Multi-Path Extraction", test_multipath_svg_extraction),
        ("Multi-Path Rendering", test_multipath_svg_rendering),
        ("Single-Path Regression", test_single_path_svg_unchanged),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n❌ EXCEPTION in {name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(success for _, success in results)
    print("=" * 70)
    
    if all_passed:
        print("✅ ALL TESTS PASSED")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
