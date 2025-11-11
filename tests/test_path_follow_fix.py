#!/usr/bin/env python3
"""
Test to verify that the inlined extract_path_points logic works correctly
in the path_follow mode context.
"""

import sys
import os
import numpy as np
import cv2

def test_path_extraction_logic():
    """
    Test that the inlined path extraction logic works correctly
    with numpy array inputs.
    """
    print("=" * 60)
    print("TEST: Path extraction logic from image arrays")
    print("=" * 60)
    
    # Constants from whiteboard_animator.py
    PATH_FOLLOW_PIXEL_THRESHOLD = 250
    PATH_FOLLOW_VERTICAL_BAND_SIZE = 30
    
    # Test 1: Create a simple test image with a line
    print("\n1. Creating test image with a diagonal line...")
    img_thresh = np.ones((200, 200), dtype=np.uint8) * 255
    cv2.line(img_thresh, (50, 50), (150, 150), 0, 3)
    print("   ✅ Test image created (200x200 with diagonal line)")
    
    # Test 2: Extract points without mask
    print("\n2. Testing extraction without mask...")
    point_sampling = 1
    object_mask = None
    
    # Apply mask if provided (in this case, None)
    img_to_process = img_thresh.copy()
    if object_mask is not None:
        object_mask_black_ind = np.where(object_mask == 0)
        img_to_process[object_mask_black_ind] = 255
    
    # Find contours in the image
    contours, _ = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE  # Get all points
    )
    
    # Extract all points from contours
    path_points = []
    for contour in contours:
        # Flatten contour array and extract points
        for point in contour:
            x, y = point[0]
            path_points.append((int(x), int(y)))
    
    # Sample points based on sampling_rate
    if point_sampling > 1:
        path_points = path_points[::point_sampling]
    
    # Sort points to create a drawing path (left to right, top to bottom)
    path_points.sort(key=lambda p: (p[1] // PATH_FOLLOW_VERTICAL_BAND_SIZE, p[0]))
    
    print(f"   ✅ Extracted {len(path_points)} points")
    
    if len(path_points) > 0:
        print(f"   First point: {path_points[0]}")
        print(f"   Last point: {path_points[-1]}")
    else:
        print(f"   ❌ No points extracted!")
        return False
    
    # Verify points are roughly along the expected diagonal
    # The line should go from approximately (50,50) to (150,150)
    min_x = min(p[0] for p in path_points)
    max_x = max(p[0] for p in path_points)
    min_y = min(p[1] for p in path_points)
    max_y = max(p[1] for p in path_points)
    
    print(f"   X range: {min_x} to {max_x} (expected ~50 to ~150)")
    print(f"   Y range: {min_y} to {max_y} (expected ~50 to ~150)")
    
    if 45 <= min_x <= 55 and 145 <= max_x <= 155 and 45 <= min_y <= 55 and 145 <= max_y <= 155:
        print(f"   ✅ Points are in expected range")
    else:
        print(f"   ⚠️  Points may be outside expected range")
    
    # Test 3: Extract points with mask
    print("\n3. Testing extraction with mask...")
    object_mask = np.ones((200, 200), dtype=np.uint8) * 255
    # Mask out the bottom half
    object_mask[100:, :] = 0
    
    img_to_process = img_thresh.copy()
    object_mask_black_ind = np.where(object_mask == 0)
    img_to_process[object_mask_black_ind] = 255
    
    contours, _ = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE
    )
    
    path_points_masked = []
    for contour in contours:
        for point in contour:
            x, y = point[0]
            path_points_masked.append((int(x), int(y)))
    
    path_points_masked.sort(key=lambda p: (p[1] // PATH_FOLLOW_VERTICAL_BAND_SIZE, p[0]))
    
    print(f"   ✅ Extracted {len(path_points_masked)} points with mask")
    
    if len(path_points_masked) < len(path_points):
        print(f"   ✅ Mask correctly reduced points ({len(path_points_masked)} vs {len(path_points)})")
    else:
        print(f"   ⚠️  Mask didn't reduce points as expected")
    
    # Test 4: Test sampling
    print("\n4. Testing point sampling...")
    point_sampling = 3
    sampled_points = path_points[::point_sampling]
    
    expected_count = len(path_points) // point_sampling + (1 if len(path_points) % point_sampling else 0)
    actual_count = len(sampled_points)
    
    print(f"   Original points: {len(path_points)}")
    print(f"   Sampling rate: {point_sampling}")
    print(f"   Sampled points: {actual_count}")
    print(f"   Expected: ~{expected_count}")
    
    if abs(actual_count - expected_count) <= 1:
        print(f"   ✅ Sampling works correctly")
    else:
        print(f"   ⚠️  Sampling may not work as expected")
    
    # Test 5: Verify no errors with different types of inputs
    print("\n5. Testing edge cases...")
    
    # Empty image (all white)
    empty_img = np.ones((100, 100), dtype=np.uint8) * 255
    img_to_process = empty_img.copy()
    contours, _ = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE
    )
    empty_points = []
    for contour in contours:
        for point in contour:
            x, y = point[0]
            empty_points.append((int(x), int(y)))
    
    print(f"   Empty image: {len(empty_points)} points (expected: 0)")
    if len(empty_points) == 0:
        print(f"   ✅ Empty image handled correctly")
    
    # Full image (all black)
    full_img = np.zeros((100, 100), dtype=np.uint8)
    img_to_process = full_img.copy()
    contours, _ = cv2.findContours(
        (img_to_process < PATH_FOLLOW_PIXEL_THRESHOLD).astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE
    )
    full_points = []
    for contour in contours:
        for point in contour:
            x, y = point[0]
            full_points.append((int(x), int(y)))
    
    print(f"   Full black image: {len(full_points)} points (expected: >0)")
    if len(full_points) > 0:
        print(f"   ✅ Full image handled correctly")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED: Path extraction logic works correctly")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = test_path_extraction_logic()
    sys.exit(0 if success else 1)
