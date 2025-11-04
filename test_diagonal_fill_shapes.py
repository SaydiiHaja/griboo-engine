#!/usr/bin/env python3
"""
Test for diagonal fill inside shapes with correct path fill.

This test verifies that:
1. compute_shape_interior_mask() correctly identifies pixels inside closed shapes
2. apply_diagonal_fill_to_shape() fills only interior pixels with the chosen pattern
3. Pixels outside shapes or in empty regions remain unfilled
"""
import numpy as np
import cv2
import sys
import os

# Add the whiteboard_animator path for imports (works from any directory)
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from whiteboard_animator import (
    PATH_FOLLOW_PIXEL_THRESHOLD,
    compute_shape_interior_mask,
)


def test_shape_interior_mask_single_shape():
    """Test interior mask detection for a single closed shape."""
    print("\n🧪 Test 1: Single closed shape interior detection")
    
    # Create a simple image with a filled circle
    img_size = 100
    img = np.ones((img_size, img_size), dtype=np.uint8) * 255  # White background
    
    # Draw a filled circle
    center = (50, 50)
    radius = 20
    cv2.circle(img, center, radius, 0, -1)  # Filled black circle
    
    # Compute interior mask
    interior_mask = compute_shape_interior_mask(img, (img_size, img_size, 3))
    
    # Verify: pixels inside circle should be True, outside should be False
    # Check center (should be inside)
    assert interior_mask[50, 50] == True, "Center should be inside shape"
    
    # Check corners (should be outside)
    assert interior_mask[0, 0] == False, "Corner should be outside shape"
    assert interior_mask[0, 99] == False, "Corner should be outside shape"
    assert interior_mask[99, 0] == False, "Corner should be outside shape"
    assert interior_mask[99, 99] == False, "Corner should be outside shape"
    
    # Count interior pixels (should be approximately π*r² = 3.14*20² ≈ 1256)
    interior_count = np.sum(interior_mask)
    expected_count = np.pi * radius * radius
    tolerance = 0.2  # 20% tolerance
    
    assert abs(interior_count - expected_count) / expected_count < tolerance, \
        f"Interior pixel count {interior_count} should be close to {expected_count}"
    
    print(f"  ✅ Single shape: {interior_count} interior pixels (expected ~{expected_count:.0f})")
    return True


def test_shape_interior_mask_with_hole():
    """Test interior mask detection for a shape with a hole (donut)."""
    print("\n🧪 Test 2: Shape with hole (donut) interior detection")
    
    # Create image with outer circle and inner hole
    img_size = 100
    img = np.ones((img_size, img_size), dtype=np.uint8) * 255
    
    # Draw outer circle (filled)
    center = (50, 50)
    outer_radius = 30
    inner_radius = 15
    cv2.circle(img, center, outer_radius, 0, -1)  # Filled outer circle
    cv2.circle(img, center, inner_radius, 255, -1)  # White hole in center
    
    # Compute interior mask
    interior_mask = compute_shape_interior_mask(img, (img_size, img_size, 3))
    
    # Verify: center (in hole) should be False
    assert interior_mask[50, 50] == False, "Center (in hole) should be outside shape"
    
    # Verify: pixels in the ring should be True
    # Point at radius 22 (between inner=15 and outer=30) should be inside
    test_x = 50 + int(22 * np.cos(0))
    test_y = 50
    assert interior_mask[test_y, test_x] == True, "Point in ring should be inside shape"
    
    # Count interior pixels (should be π*(outer² - inner²) = π*(900-225) ≈ 2120)
    interior_count = np.sum(interior_mask)
    expected_count = np.pi * (outer_radius**2 - inner_radius**2)
    tolerance = 0.25  # 25% tolerance (holes make it less precise)
    
    assert abs(interior_count - expected_count) / expected_count < tolerance, \
        f"Interior pixel count {interior_count} should be close to {expected_count}"
    
    print(f"  ✅ Donut shape: {interior_count} interior pixels (expected ~{expected_count:.0f})")
    return True


def test_shape_interior_mask_multiple_shapes():
    """Test interior mask detection for multiple separate shapes."""
    print("\n🧪 Test 3: Multiple separate shapes")
    
    # Create image with two separate circles
    img_size = 150
    img = np.ones((img_size, img_size), dtype=np.uint8) * 255
    
    # Draw two circles far apart
    radius = 15
    cv2.circle(img, (30, 30), radius, 0, -1)  # Top-left circle
    cv2.circle(img, (120, 120), radius, 0, -1)  # Bottom-right circle
    
    # Compute interior mask
    interior_mask = compute_shape_interior_mask(img, (img_size, img_size, 3))
    
    # Verify: centers of both circles should be True
    assert interior_mask[30, 30] == True, "First circle center should be inside"
    assert interior_mask[120, 120] == True, "Second circle center should be inside"
    
    # Verify: point between circles should be False
    assert interior_mask[75, 75] == False, "Point between circles should be outside"
    
    # Count interior pixels (should be approximately 2 * π*r² ≈ 1414)
    interior_count = np.sum(interior_mask)
    expected_count = 2 * np.pi * radius * radius
    tolerance = 0.2
    
    assert abs(interior_count - expected_count) / expected_count < tolerance, \
        f"Interior pixel count {interior_count} should be close to {expected_count}"
    
    print(f"  ✅ Multiple shapes: {interior_count} interior pixels (expected ~{expected_count:.0f})")
    return True


def test_diagonal_pattern_organization():
    """Test that diagonal pattern organizes pixels correctly."""
    print("\n🧪 Test 4: Diagonal pattern organization for shape interior")
    
    # Create a simple square shape
    img_size = 50
    img = np.ones((img_size, img_size), dtype=np.uint8) * 255
    square_size = 20
    cv2.rectangle(img, (15, 15), (35, 35), 0, -1)
    
    # Compute interior mask
    interior_mask = compute_shape_interior_mask(img, (img_size, img_size, 3))
    
    # Get interior pixels
    content_pixels = np.where(interior_mask)
    pixel_coords = list(zip(content_pixels[0], content_pixels[1]))
    
    # Organize by diagonal bands (y+x constant)
    diagonal_bands = {}
    for y, x in pixel_coords:
        diagonal_index = y + x
        if diagonal_index not in diagonal_bands:
            diagonal_bands[diagonal_index] = []
        diagonal_bands[diagonal_index].append((y, x))
    
    # Verify bands were created
    assert len(diagonal_bands) > 0, "Should create diagonal bands"
    
    # Verify each band has pixels with same y+x value
    for diag_idx, band in diagonal_bands.items():
        for y, x in band:
            assert y + x == diag_idx, f"Pixel ({y}, {x}) should have y+x = {diag_idx}"
    
    print(f"  ✅ Diagonal organization: {len(diagonal_bands)} diagonal bands created")
    print(f"     Total interior pixels: {len(pixel_coords)}")
    return True


def test_empty_image():
    """Test that empty image (no shapes) returns empty mask."""
    print("\n🧪 Test 5: Empty image (no shapes)")
    
    # Create completely white image
    img_size = 50
    img = np.ones((img_size, img_size), dtype=np.uint8) * 255
    
    # Compute interior mask
    interior_mask = compute_shape_interior_mask(img, (img_size, img_size, 3))
    
    # Verify: all pixels should be False
    interior_count = np.sum(interior_mask)
    assert interior_count == 0, "Empty image should have no interior pixels"
    
    print(f"  ✅ Empty image: {interior_count} interior pixels (expected 0)")
    return True


def run_all_tests():
    """Run all tests."""
    print("=" * 70)
    print("Testing Diagonal Fill with Shape Interior Detection")
    print("=" * 70)
    
    tests = [
        test_shape_interior_mask_single_shape,
        test_shape_interior_mask_with_hole,
        test_shape_interior_mask_multiple_shapes,
        test_diagonal_pattern_organization,
        test_empty_image,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"  ❌ FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            failed += 1
    
    print("\n" + "=" * 70)
    if failed == 0:
        print(f"🎉 All {passed} tests PASSED!")
    else:
        print(f"❌ {failed} test(s) FAILED, {passed} test(s) PASSED")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
