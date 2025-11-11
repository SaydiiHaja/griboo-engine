#!/usr/bin/env python3
"""
Unit test for pen_up mask logic.

This tests the core logic of the pen_up fix without running the full animator.
It verifies that only pixels in drawn regions are copied to the final frame.
"""

import sys
import os
import numpy as np
import cv2

# Import constants from whiteboard_animator
# Note: This requires whiteboard_animator to be importable, which may require dependencies
# If import fails, fall back to hardcoded values for testing purposes
try:
    from whiteboard_animator import PATH_FOLLOW_DRAW_RADIUS, PATH_FOLLOW_MASK_DILATION_BUFFER
except ImportError:
    # Fallback values for testing without full dependencies
    PATH_FOLLOW_DRAW_RADIUS = 2
    PATH_FOLLOW_MASK_DILATION_BUFFER = 5
    print("⚠️  Warning: Using fallback constants (whiteboard_animator not importable)")

def test_mask_logic():
    """Test that the mask logic correctly identifies drawn vs non-drawn regions."""
    
    print("="*60)
    print("Testing pen_up mask logic")
    print("="*60)
    
    # Simulate a simple scenario:
    # - Image is 100x100
    # - Two separate line segments were drawn (pen up between them)
    # - Segment 1: points from (10,10) to (30,10)
    # - Segment 2: points from (50,50) to (70,50)
    # - No line should be drawn between (30,10) and (50,50)
    
    width, height = 100, 100
    
    # Create drawn_points set (simulating what would be in the actual code)
    drawn_points = set()
    
    # Segment 1: horizontal line at y=10
    for x in range(10, 31):
        drawn_points.add((x, 10))
    
    # Segment 2: horizontal line at y=50
    for x in range(50, 71):
        drawn_points.add((x, 50))
    
    print(f"\n1. Simulated drawing:")
    print(f"   Segment 1: {len([p for p in drawn_points if p[1] == 10])} points at y=10")
    print(f"   Segment 2: {len([p for p in drawn_points if p[1] == 50])} points at y=50")
    print(f"   Total drawn points: {len(drawn_points)}")
    
    # Create the mask as in the fix
    drawn_mask = np.zeros((height, width), dtype=np.uint8)
    for lx, ly in drawn_points:
        if 0 <= ly < height and 0 <= lx < width:
            drawn_mask[ly, lx] = 255
    
    # Dilate the mask (using the same logic as the fix)
    kernel_size = PATH_FOLLOW_DRAW_RADIUS * 2 + PATH_FOLLOW_MASK_DILATION_BUFFER
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    drawn_mask_dilated = cv2.dilate(drawn_mask, kernel, iterations=1)
    
    print(f"\n2. Mask creation:")
    print(f"   Original mask non-zero pixels: {np.count_nonzero(drawn_mask)}")
    print(f"   Dilated mask non-zero pixels: {np.count_nonzero(drawn_mask_dilated)}")
    print(f"   Dilation kernel size: {kernel_size}x{kernel_size}")
    
    # Check critical regions
    # Region 1: On segment 1 (should be masked)
    on_segment1 = drawn_mask_dilated[10, 20] > 0
    
    # Region 2: On segment 2 (should be masked)
    on_segment2 = drawn_mask_dilated[50, 60] > 0
    
    # Region 3: Between segments (should NOT be masked - the "phantom line" area)
    # Check a point roughly between the two segments
    between_segments = drawn_mask_dilated[30, 40] > 0
    
    print(f"\n3. Mask validation:")
    print(f"   Point on segment 1 (20, 10): {'MASKED' if on_segment1 else 'NOT MASKED'}")
    print(f"   Point on segment 2 (60, 50): {'MASKED' if on_segment2 else 'NOT MASKED'}")
    print(f"   Point between segments (40, 30): {'MASKED' if between_segments else 'NOT MASKED'}")
    
    # Verify expectations
    success = True
    if not on_segment1:
        print("   ❌ FAIL: Segment 1 should be masked")
        success = False
    else:
        print("   ✅ PASS: Segment 1 correctly masked")
    
    if not on_segment2:
        print("   ❌ FAIL: Segment 2 should be masked")
        success = False
    else:
        print("   ✅ PASS: Segment 2 correctly masked")
    
    if between_segments:
        print("   ❌ FAIL: Gap between segments should NOT be masked")
        success = False
    else:
        print("   ✅ PASS: Gap between segments correctly NOT masked")
    
    # Visualize the mask (optional, for debugging)
    if False:  # Set to True to save debug images
        cv2.imwrite('/tmp/drawn_mask.png', drawn_mask)
        cv2.imwrite('/tmp/drawn_mask_dilated.png', drawn_mask_dilated)
        print(f"\n   Debug images saved to /tmp/")
    
    print("\n" + "="*60)
    if success:
        print("✅ TEST PASSED: Mask logic is correct!")
        print("   - Drawn segments are masked")
        print("   - Gaps between segments are NOT masked")
        print("   - This prevents phantom lines from appearing")
    else:
        print("❌ TEST FAILED: Mask logic has issues")
    print("="*60)
    
    return 0 if success else 1


if __name__ == "__main__":
    import sys
    sys.exit(test_mask_logic())
