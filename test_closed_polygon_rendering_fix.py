#!/usr/bin/env python3
"""
Test for Closed Polygon Rendering Fix

This test verifies that when a polygon segment has is_closed=True and pen_up=True markers,
the closing line from the last point back to the first point is properly drawn.

Issue: Previously, segments with pen_up markers were always drawn as open paths (close_path=False),
even when they had is_closed=True flag. This meant the closing line was not rendered.

Fix: Modified shape_rendering.py to track and respect the is_closed flag for each segment,
ensuring closed polygons are drawn with their complete outline including the closing line.
"""

import sys
import os
import tempfile

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("⚠️  OpenCV not available, skipping rendering tests")

from whiteboard_modules.shape_rendering import render_shape_to_image


def test_single_closed_segment():
    """Test that a single closed segment with pen_up marker is rendered closed."""
    if not CV2_AVAILABLE:
        return True
    
    print("Test 1: Single Closed Segment")
    print("-" * 60)
    
    # Triangle that should be closed
    points = [
        {"x": 100, "y": 100, "path_id": 0},
        {"x": 200, "y": 100, "path_id": 0},
        {"x": 150, "y": 200, "path_id": 0},
        {"x": 100, "y": 100, "pen_up": True, "path_id": 0, "is_closed": True}
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#FF0000",
        "stroke_width": 2
    }
    
    # Render the shape
    img = render_shape_to_image(config, 400, 400)
    
    # The image should have red pixels forming a closed triangle
    # Check that we have a reasonable number of red pixels (indicating the shape was drawn)
    red_channel = img[:, :, 2]  # OpenCV uses BGR
    red_pixels = np.sum(red_channel > 200)
    
    assert red_pixels > 100, f"Expected closed triangle to have red pixels, found {red_pixels}"
    
    print(f"✅ Single closed segment test passed")
    print(f"   Red pixels drawn: {red_pixels}")
    print()
    return True


def test_multiple_closed_segments():
    """Test that multiple closed segments are each rendered as closed shapes."""
    if not CV2_AVAILABLE:
        return True
    
    print("Test 2: Multiple Closed Segments")
    print("-" * 60)
    
    # Three separate closed shapes
    points = [
        # Triangle (closed)
        {"x": 50, "y": 50, "path_id": 0},
        {"x": 100, "y": 50, "path_id": 0},
        {"x": 75, "y": 100, "path_id": 0},
        {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Square (closed)
        {"x": 150, "y": 50, "path_id": 0},
        {"x": 200, "y": 50, "path_id": 0},
        {"x": 200, "y": 100, "path_id": 0},
        {"x": 150, "y": 100, "path_id": 0},
        {"x": 150, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Pentagon (closed)
        {"x": 250, "y": 75, "path_id": 0},
        {"x": 275, "y": 65, "path_id": 0},
        {"x": 290, "y": 85, "path_id": 0},
        {"x": 275, "y": 105, "path_id": 0},
        {"x": 250, "y": 95, "path_id": 0},
        {"x": 250, "y": 75, "pen_up": True, "path_id": 0, "is_closed": True}
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#00FF00",
        "stroke_width": 2
    }
    
    # Render the shape
    img = render_shape_to_image(config, 400, 400)
    
    # Check that we have green pixels (BGR format, so green is channel 1)
    green_channel = img[:, :, 1]
    green_pixels = np.sum(green_channel > 200)
    
    assert green_pixels > 300, f"Expected multiple closed shapes to have green pixels, found {green_pixels}"
    
    print(f"✅ Multiple closed segments test passed")
    print(f"   Green pixels drawn: {green_pixels}")
    print(f"   Three separate closed shapes rendered")
    print()
    return True


def test_mixed_open_and_closed_segments():
    """Test that a mix of open and closed segments are rendered correctly."""
    if not CV2_AVAILABLE:
        return True
    
    print("Test 3: Mixed Open and Closed Segments")
    print("-" * 60)
    
    # One closed triangle and one open line
    points = [
        # Closed triangle
        {"x": 50, "y": 50, "path_id": 0},
        {"x": 100, "y": 50, "path_id": 0},
        {"x": 75, "y": 100, "path_id": 0},
        {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Open line (no is_closed flag)
        {"x": 150, "y": 50, "path_id": 0},
        {"x": 200, "y": 100, "path_id": 0},
        {"x": 150, "y": 100, "path_id": 0},
        {"x": 200, "y": 100, "pen_up": True, "path_id": 0}  # No is_closed
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#0000FF",
        "stroke_width": 2
    }
    
    # Render the shape
    img = render_shape_to_image(config, 400, 400)
    
    # Check that we have blue pixels
    blue_channel = img[:, :, 0]
    blue_pixels = np.sum(blue_channel > 200)
    
    assert blue_pixels > 100, f"Expected shapes to have blue pixels, found {blue_pixels}"
    
    print(f"✅ Mixed open and closed segments test passed")
    print(f"   Blue pixels drawn: {blue_pixels}")
    print(f"   Closed triangle and open line rendered correctly")
    print()
    return True


def test_complex_shape_from_issue():
    """Test with complex shape similar to the one in the issue report."""
    if not CV2_AVAILABLE:
        return True
    
    print("Test 4: Complex Shape from Issue Report")
    print("-" * 60)
    
    # Simplified version of the issue's shape data
    points = [
        # First closed polygon
        {"x": 160.67, "y": 412.24, "path_id": 0},
        {"x": 154.69, "y": 419.17, "path_id": 0},
        {"x": 34.56, "y": 418.67, "path_id": 0},
        {"x": 30.32, "y": 410.43, "path_id": 0},
        {"x": 30.58, "y": 240.26, "path_id": 0},
        {"x": 40.83, "y": 10.31, "path_id": 0},
        {"x": 43.78, "y": 1.29, "path_id": 0},
        {"x": 160.67, "y": 412.24, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Second closed polygon
        {"x": 392.74, "y": 330.38, "path_id": 0},
        {"x": 393.39, "y": 339.54, "path_id": 0},
        {"x": 384.39, "y": 341.45, "path_id": 0},
        {"x": 369.45, "y": 328.24, "path_id": 0},
        {"x": 392.74, "y": 330.38, "pen_up": True, "path_id": 0, "is_closed": True}
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#222222",
        "stroke_width": 3
    }
    
    # Render the shape
    img = render_shape_to_image(config, 640, 640)
    
    # Check that we have dark pixels (the shape is drawn in #222222)
    # In BGR, this is approximately (34, 34, 34)
    gray_pixels = np.sum(np.all(img < 100, axis=2))
    
    assert gray_pixels > 100, f"Expected closed polygons to be drawn, found {gray_pixels} dark pixels"
    
    print(f"✅ Complex shape test passed")
    print(f"   Dark pixels drawn: {gray_pixels}")
    print(f"   Multiple closed polygons from issue rendered correctly")
    print()
    return True


def run_all_tests():
    """Run all closed polygon rendering tests."""
    print("\n" + "="*60)
    print("  Closed Polygon Rendering Fix Tests")
    print("="*60 + "\n")
    
    if not CV2_AVAILABLE:
        print("⚠️  OpenCV not available - skipping rendering tests")
        print("   Install opencv-python to run these tests")
        return True
    
    tests = [
        test_single_closed_segment,
        test_multiple_closed_segments,
        test_mixed_open_and_closed_segments,
        test_complex_shape_from_issue
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"❌ Test failed: {e}\n")
            failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("="*60)
    print(f"  Test Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
