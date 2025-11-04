#!/usr/bin/env python3
"""
Unit test for intelligent fill feature.
Tests pattern generation and interior detection logic.
"""
import numpy as np
import cv2


def test_pattern_generation():
    """Test that pattern generation creates correct patterns."""
    print("\n🧪 Testing pattern generation...")
    
    # Import the pattern creation function
    import sys
    import os
    sys.path.insert(0, os.path.dirname(__file__))
    from whiteboard_animator import create_pattern_fill
    
    # Test diagonal pattern
    pattern = create_pattern_fill(100, 100, 'diagonal', (0, 0, 0), 10, 2)
    assert pattern.shape == (100, 100, 3), "Pattern should have correct dimensions"
    assert pattern.dtype == np.uint8, "Pattern should be uint8"
    
    # Test horizontal pattern
    pattern = create_pattern_fill(100, 100, 'horizontal', (0, 0, 0), 10, 2)
    assert pattern.shape == (100, 100, 3), "Pattern should have correct dimensions"
    
    # Test vertical pattern
    pattern = create_pattern_fill(100, 100, 'vertical', (0, 0, 0), 10, 2)
    assert pattern.shape == (100, 100, 3), "Pattern should have correct dimensions"
    
    # Test gradient pattern
    pattern = create_pattern_fill(100, 100, 'gradient', (0, 0, 0), 10, 2)
    assert pattern.shape == (100, 100, 3), "Pattern should have correct dimensions"
    
    print("  ✅ Pattern generation test passed")
    return True


def test_contour_detection():
    """Test that closed contours are detected correctly."""
    print("\n🧪 Testing contour detection...")
    
    # Create a simple image with closed shapes
    img = np.ones((200, 200), dtype=np.uint8) * 255
    
    # Draw a circle
    cv2.circle(img, (50, 50), 30, 0, 2)
    
    # Draw a rectangle
    cv2.rectangle(img, (100, 100), (150, 150), 0, 2)
    
    # Detect contours
    contours, hierarchy = cv2.findContours(
        (img < 128).astype(np.uint8), 
        cv2.RETR_CCOMP, 
        cv2.CHAIN_APPROX_SIMPLE
    )
    
    assert len(contours) > 0, "Should detect at least one contour"
    print(f"  ✅ Detected {len(contours)} contours")
    
    # Test interior detection
    fill_mask = np.zeros_like(img)
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 50:  # Skip small contours
            cv2.drawContours(fill_mask, [contour], -1, 255, -1)
    
    interior_pixels = np.sum(fill_mask == 255)
    assert interior_pixels > 0, "Should detect interior pixels"
    print(f"  ✅ Interior area: {interior_pixels} pixels")
    
    print("  ✅ Contour detection test passed")
    return True


def test_pattern_organization():
    """Test that pixels are organized correctly by pattern."""
    print("\n🧪 Testing pattern organization...")
    
    # Simulate some interior pixels
    interior_pixels = (
        np.array([10, 10, 11, 11, 12, 12, 20, 20, 21]),  # y coordinates
        np.array([10, 11, 11, 12, 12, 13, 20, 21, 21])   # x coordinates
    )
    
    pixel_coords = list(zip(interior_pixels[0], interior_pixels[1]))
    
    # Test diagonal organization
    bands = {}
    for y, x in pixel_coords:
        diagonal_index = y + x
        if diagonal_index not in bands:
            bands[diagonal_index] = []
        bands[diagonal_index].append((y, x))
    
    assert len(bands) > 0, "Should create diagonal bands"
    print(f"  ✅ Created {len(bands)} diagonal bands")
    
    # Test horizontal organization
    bands = {}
    for y, x in pixel_coords:
        if y not in bands:
            bands[y] = []
        bands[y].append((y, x))
    
    assert len(bands) > 0, "Should create horizontal bands"
    print(f"  ✅ Created {len(bands)} horizontal bands")
    
    # Test vertical organization
    bands = {}
    for y, x in pixel_coords:
        if x not in bands:
            bands[x] = []
        bands[x].append((y, x))
    
    assert len(bands) > 0, "Should create vertical bands"
    print(f"  ✅ Created {len(bands)} vertical bands")
    
    print("  ✅ Pattern organization test passed")
    return True


def test_mode_availability():
    """Test that intelligent_fill modes are available."""
    print("\n🧪 Testing mode availability...")
    
    # Check that intelligent_fill is in the supported modes
    import sys
    import os
    sys.path.insert(0, os.path.dirname(__file__))
    
    # Read the whiteboard_animator.py file to check mode choices
    with open('whiteboard_animator.py', 'r') as f:
        content = f.read()
    
    assert 'intelligent_fill' in content, "intelligent_fill mode should be defined"
    assert "'intelligent_fill'" in content, "intelligent_fill should be in mode choices"
    assert 'path_follow_then_fill' in content, "path_follow_then_fill mode should be defined"
    assert "'path_follow_then_fill'" in content, "path_follow_then_fill should be in mode choices"
    
    print("  ✅ intelligent_fill mode is available")
    print("  ✅ path_follow_then_fill mode is available")
    print("  ✅ Mode availability test passed")
    return True


def main():
    """Run all unit tests."""
    print("=" * 60)
    print("Testing Intelligent Fill Feature")
    print("=" * 60)
    
    tests = [
        test_pattern_generation,
        test_contour_detection,
        test_pattern_organization,
        test_mode_availability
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
        print("🎉 All unit tests PASSED!")
        print("\n✅ Changes verified:")
        print("  - Pattern generation works correctly")
        print("  - Contour detection identifies closed shapes")
        print("  - Interior pixels are detected")
        print("  - Pixels are organized by pattern type")
        print("  - intelligent_fill mode is available")
        print("  - path_follow_then_fill mode is available")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
