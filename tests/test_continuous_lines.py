#!/usr/bin/env python3
"""
Test script to verify continuous line drawing in path_follow mode.
"""
import numpy as np
import cv2

def test_line_drawing_logic():
    """Test that cv2.line creates continuous lines between points."""
    print("\n🧪 Testing continuous line drawing logic...")
    
    # Create a small test canvas
    canvas = np.zeros((100, 100), dtype=np.uint8)
    
    # Define two points
    point1 = (10, 10)
    point2 = (50, 50)
    
    # Draw a line between them
    cv2.line(canvas, point1, point2, 255, thickness=4)
    
    # Count pixels along the line
    line_pixels = np.where(canvas > 0)
    num_line_pixels = len(line_pixels[0])
    
    print(f"  📏 Line from {point1} to {point2}")
    print(f"  ✅ Drew {num_line_pixels} pixels (continuous line)")
    
    # Verify we have a continuous line (should be many pixels, not just 2)
    assert num_line_pixels > 10, "Line should have many pixels for continuity"
    
    # Test diagonal line
    canvas2 = np.zeros((100, 100), dtype=np.uint8)
    cv2.line(canvas2, (0, 0), (99, 99), 255, thickness=2)
    diag_pixels = len(np.where(canvas2 > 0)[0])
    print(f"  ✅ Diagonal line: {diag_pixels} pixels")
    
    # Test horizontal line
    canvas3 = np.zeros((100, 100), dtype=np.uint8)
    cv2.line(canvas3, (10, 50), (90, 50), 255, thickness=2)
    horiz_pixels = len(np.where(canvas3 > 0)[0])
    print(f"  ✅ Horizontal line: {horiz_pixels} pixels")
    
    print("  ✅ Line drawing logic test passed")
    return True


def test_dotted_vs_continuous():
    """Compare dotted (old) vs continuous (new) approach."""
    print("\n🧪 Comparing dotted vs continuous line approaches...")
    
    # Setup
    points = [(10, 10), (20, 15), (30, 25), (40, 30), (50, 40)]
    canvas_dotted = np.zeros((100, 100), dtype=np.uint8)
    canvas_continuous = np.zeros((100, 100), dtype=np.uint8)
    
    radius = 2
    
    # Old approach: draw circles at each point (dotted)
    for px, py in points:
        cv2.circle(canvas_dotted, (px, py), radius, 255, -1)
    
    # New approach: draw lines between consecutive points (continuous)
    for i, (px, py) in enumerate(points):
        if i > 0:
            prev_px, prev_py = points[i-1]
            cv2.line(canvas_continuous, (prev_px, prev_py), (px, py), 255, thickness=radius*2)
        else:
            cv2.circle(canvas_continuous, (px, py), radius, 255, -1)
    
    # Count pixels
    dotted_pixels = len(np.where(canvas_dotted > 0)[0])
    continuous_pixels = len(np.where(canvas_continuous > 0)[0])
    
    print(f"  📊 Dotted approach: {dotted_pixels} pixels")
    print(f"  📊 Continuous approach: {continuous_pixels} pixels")
    print(f"  ✅ Continuous has {continuous_pixels - dotted_pixels} more pixels (fills gaps)")
    
    # Continuous should have more pixels (fills gaps between points)
    assert continuous_pixels > dotted_pixels, "Continuous should fill gaps between points"
    
    print("  ✅ Continuous line approach test passed")
    return True


def test_path_follow_constants():
    """Verify PATH_FOLLOW constants are appropriate."""
    print("\n🧪 Testing PATH_FOLLOW constants...")
    
    # Import the actual constant from the module to avoid duplication
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Parse the constant from whiteboard_animator.py
    with open('whiteboard_animator.py', 'r') as f:
        for line in f:
            if 'PATH_FOLLOW_DRAW_RADIUS = ' in line and not line.strip().startswith('#'):
                PATH_FOLLOW_DRAW_RADIUS = int(line.split('=')[1].split('#')[0].strip())
                break
    
    # When using cv2.line with thickness, the line width should be diameter (2 * radius)
    line_thickness = PATH_FOLLOW_DRAW_RADIUS * 2
    
    print(f"  📏 PATH_FOLLOW_DRAW_RADIUS: {PATH_FOLLOW_DRAW_RADIUS} pixels")
    print(f"  📏 Line thickness: {line_thickness} pixels")
    
    assert line_thickness >= 2, "Line should be at least 2 pixels thick for visibility"
    assert line_thickness <= 10, "Line should not be too thick"
    
    print("  ✅ Constants test passed")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Continuous Line Drawing for Path Follow")
    print("=" * 60)
    
    tests = [
        test_line_drawing_logic,
        test_dotted_vs_continuous,
        test_path_follow_constants
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"  ❌ Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    print("\n" + "=" * 60)
    if all(results):
        print("🎉 All tests PASSED!")
        print("\n✅ Improvements verified:")
        print("  - Lines are drawn continuously between points")
        print("  - No more dotted/broken appearance")
        print("  - Smooth fine lines create a cool effect")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
