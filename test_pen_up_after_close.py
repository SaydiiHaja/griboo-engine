#!/usr/bin/env python3
"""
Test for pen_up after is_closed behavior.

This test verifies that when a point has both is_closed=True and pen_up=True,
the pen should be lifted AFTER the closing line is drawn, preventing unwanted
lines to the next segment.

Issue: When drawing multiple closed shapes in sequence, an unwanted line appears
between the end of one closed shape and the start of the next shape, even though
the pen_up marker is present.

Expected behavior:
1. Draw the segment up to the pen_up point
2. If is_closed=True, draw the closing line back to the first point
3. Lift the pen (no line to the next segment's first point)
4. Move to the next segment's first point without drawing
"""

import sys
import os
import cv2
import numpy as np

from whiteboard_modules.shape_rendering import render_shape_to_image


def test_no_line_between_closed_segments():
    """Test that no unwanted line appears between two closed segments."""
    print("Test: No Line Between Closed Segments")
    print("-" * 60)
    
    # Two separate closed triangles that are far apart
    # There should be NO line connecting them
    points = [
        # First triangle (top-left)
        {"x": 50, "y": 50, "path_id": 0},
        {"x": 150, "y": 50, "path_id": 0},
        {"x": 100, "y": 150, "path_id": 0},
        {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Second triangle (bottom-right) - far from first
        {"x": 300, "y": 300, "path_id": 0},
        {"x": 400, "y": 300, "path_id": 0},
        {"x": 350, "y": 400, "path_id": 0},
        {"x": 300, "y": 300, "pen_up": True, "path_id": 0, "is_closed": True}
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#FF0000",
        "stroke_width": 3
    }
    
    # Render the shape
    img = render_shape_to_image(config, 500, 500)
    
    # Check that there are NO red pixels in the region between the two triangles
    # The region between (150, 150) and (300, 300) should be white (no line)
    
    # Check a diagonal line from (200, 200) to (250, 250) - should be white
    has_unwanted_line = False
    for i in range(10):
        x = int(200 + i * 5)
        y = int(200 + i * 5)
        if 0 <= y < img.shape[0] and 0 <= x < img.shape[1]:
            pixel = img[y, x]
            # BGR format - red is (0, 0, 255), white is (255, 255, 255)
            # Check if pixel is NOT white (meaning there's a line drawn)
            is_white = (pixel[0] > 250 and pixel[1] > 250 and pixel[2] > 250)
            if not is_white:
                has_unwanted_line = True
                print(f"   Found non-white pixel at ({x}, {y}): {pixel}")
                break
    
    if has_unwanted_line:
        # Save debug image
        cv2.imwrite('/tmp/test_pen_up_issue.png', img)
        print(f"   ❌ FAIL: Unwanted line found between closed segments")
        print(f"   Debug image saved to /tmp/test_pen_up_issue.png")
        return False
    else:
        print(f"   ✅ PASS: No unwanted line between closed segments")
        return True


def test_three_closed_shapes_in_sequence():
    """Test three closed shapes in sequence with no connecting lines."""
    print("\nTest: Three Closed Shapes In Sequence")
    print("-" * 60)
    
    # Three separate closed squares positioned in a diagonal
    points = [
        # Square 1 (top-left)
        {"x": 50, "y": 50, "path_id": 0},
        {"x": 100, "y": 50, "path_id": 0},
        {"x": 100, "y": 100, "path_id": 0},
        {"x": 50, "y": 100, "path_id": 0},
        {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Square 2 (middle)
        {"x": 200, "y": 200, "path_id": 0},
        {"x": 250, "y": 200, "path_id": 0},
        {"x": 250, "y": 250, "path_id": 0},
        {"x": 200, "y": 250, "path_id": 0},
        {"x": 200, "y": 200, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Square 3 (bottom-right)
        {"x": 350, "y": 350, "path_id": 0},
        {"x": 400, "y": 350, "path_id": 0},
        {"x": 400, "y": 400, "path_id": 0},
        {"x": 350, "y": 400, "path_id": 0},
        {"x": 350, "y": 350, "pen_up": True, "path_id": 0, "is_closed": True}
    ]
    
    config = {
        "shape": "polygon",
        "points": points,
        "color": "#0000FF",
        "stroke_width": 3
    }
    
    # Render the shape
    img = render_shape_to_image(config, 500, 500)
    
    # Check that there are NO blue pixels in the gaps
    # Between square 1 and 2: check around (125, 125)
    # Between square 2 and 3: check around (275, 275)
    
    has_unwanted_line = False
    test_points = [
        (125, 125),  # Between square 1 and 2
        (275, 275),  # Between square 2 and 3
    ]
    
    for x, y in test_points:
        if 0 <= y < img.shape[0] and 0 <= x < img.shape[1]:
            pixel = img[y, x]
            # BGR format - blue is (255, 0, 0), white is (255, 255, 255)
            # Check if pixel is NOT white (meaning there's a line drawn)
            is_white = (pixel[0] > 250 and pixel[1] > 250 and pixel[2] > 250)
            if not is_white:
                has_unwanted_line = True
                print(f"   Found non-white pixel at ({x}, {y}): {pixel}")
                break
    
    if has_unwanted_line:
        cv2.imwrite('/tmp/test_pen_up_three_shapes.png', img)
        print(f"   ❌ FAIL: Unwanted line found between closed segments")
        print(f"   Debug image saved to /tmp/test_pen_up_three_shapes.png")
        return False
    else:
        print(f"   ✅ PASS: No unwanted lines between three closed shapes")
        return True


def run_all_tests():
    """Run all pen_up after is_closed tests."""
    print("\n" + "="*60)
    print("  Pen Up After Close Tests")
    print("="*60 + "\n")
    
    tests = [
        test_no_line_between_closed_segments,
        test_three_closed_shapes_in_sequence
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*60)
    print(f"  Test Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
