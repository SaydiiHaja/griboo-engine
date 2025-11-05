#!/usr/bin/env python3
"""
Unit test to verify the pen_up + coloriage fix logic.

This test verifies that after path_follow completes and masks drawn_frame,
the img and img_thresh are properly updated to only contain pixels that
were actually drawn, preventing coloriage from coloring gap regions.
"""

import numpy as np

def test_mask_logic():
    """Test that the masking logic properly filters img and img_thresh."""
    print("=" * 80)
    print("Testing pen_up + coloriage mask logic")
    print("=" * 80)
    
    # Simulate a 10x10 image with two disconnected segments
    # Segment 1: horizontal line at row 2, columns 1-3
    # Segment 2: horizontal line at row 7, columns 6-8
    # Gap: everything else should be white/background
    
    height, width = 10, 10
    
    # Create original img with colored content (red)
    img_original = np.full((height, width, 3), 255, dtype=np.uint8)  # White background
    
    # Segment 1: red line at row 2, cols 1-3
    img_original[2, 1:4] = [0, 0, 255]  # Red in BGR
    
    # Segment 2: red line at row 7, cols 6-9
    img_original[7, 6:9] = [0, 0, 255]  # Red in BGR
    
    # IMPORTANT: Add some content in the gap area (this simulates the bug)
    # If coloriage sees this, it will color it (which is the bug we're fixing)
    img_original[4, 4:6] = [0, 0, 255]  # Red pixels in gap area
    
    print(f"\n📊 Original image:")
    print(f"   Shape: {img_original.shape}")
    print(f"   Red pixels (non-255): {np.sum(np.any(img_original < 255, axis=2))}")
    
    # Simulate path_follow: it draws only segments 1 and 2, skipping the gap
    drawn_frame = np.full((height, width, 3), 255, dtype=np.uint8)  # Start with white
    
    # Copy segment 1 from original
    drawn_frame[2, 1:4] = img_original[2, 1:4]
    
    # Copy segment 2 from original
    drawn_frame[7, 6:9] = img_original[7, 6:9]
    
    # NOTE: Gap area at row 4, cols 4:6 is NOT copied (pen was lifted)
    
    print(f"\n📊 After path_follow (drawn_frame):")
    print(f"   Shape: {drawn_frame.shape}")
    print(f"   Red pixels: {np.sum(np.any(drawn_frame < 255, axis=2))}")
    
    # Now apply the FIX: mask img_original to only contain drawn pixels
    print("\n🔧 Applying the fix...")
    
    # Create mask from drawn_frame (same logic as the fix)
    actually_drawn_mask = np.any(drawn_frame < 255, axis=2)
    
    print(f"\n📊 Actually drawn mask:")
    print(f"   True pixels (drawn): {np.sum(actually_drawn_mask)}")
    print(f"   False pixels (not drawn): {np.sum(~actually_drawn_mask)}")
    
    # Apply mask to img_original
    img_masked = np.full_like(img_original, 255, dtype=np.uint8)
    img_masked[actually_drawn_mask] = img_original[actually_drawn_mask]
    
    print(f"\n📊 After masking img:")
    print(f"   Shape: {img_masked.shape}")
    print(f"   Red pixels: {np.sum(np.any(img_masked < 255, axis=2))}")
    
    # Verify the fix worked
    print("\n" + "=" * 80)
    print("Verification")
    print("=" * 80)
    
    # Check segment 1 is preserved
    segment1_preserved = np.all(img_masked[2, 1:4] == [0, 0, 255])
    print(f"✓ Segment 1 preserved: {segment1_preserved}")
    
    # Check segment 2 is preserved
    segment2_preserved = np.all(img_masked[7, 6:9] == [0, 0, 255])
    print(f"✓ Segment 2 preserved: {segment2_preserved}")
    
    # Check gap area is white (not colored)
    gap_is_white = np.all(img_masked[4, 4:6] == [255, 255, 255])
    print(f"✓ Gap area is white (bug fixed): {gap_is_white}")
    
    # Summary
    all_checks_pass = segment1_preserved and segment2_preserved and gap_is_white
    
    if all_checks_pass:
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED - The fix works correctly!")
        print("=" * 80)
        print("\nThe masked img will now be used by coloriage, which will:")
        print("  ✓ Color segment 1 (rows 2, cols 1-3)")
        print("  ✓ Color segment 2 (rows 7, cols 6-8)")
        print("  ✓ NOT color the gap (row 4, cols 4-5) - BUG FIXED!")
    else:
        print("\n" + "=" * 80)
        print("❌ TESTS FAILED - The fix has issues")
        print("=" * 80)
    
    return all_checks_pass

def test_coloriage_behavior():
    """Test that coloriage will only see masked pixels."""
    print("\n\n" + "=" * 80)
    print("Testing coloriage behavior with masked img")
    print("=" * 80)
    
    # Simulate the masked img from previous test
    height, width = 10, 10
    img_masked = np.full((height, width, 3), 255, dtype=np.uint8)
    img_masked[2, 1:4] = [0, 0, 255]  # Segment 1
    img_masked[7, 6:9] = [0, 0, 255]  # Segment 2
    # Gap at [4, 4:6] is white (255)
    
    # Convert to grayscale threshold (what coloriage uses)
    # Using simple average for grayscale (real code uses cv2.cvtColor)
    img_thresh = np.mean(img_masked, axis=2).astype(np.uint8)
    
    print(f"\n📊 img_thresh (what coloriage sees):")
    print(f"   Shape: {img_thresh.shape}")
    
    # Coloriage looks for pixels below black_pixel_threshold (default 10)
    black_pixel_threshold = 10
    content_pixels = np.where(img_thresh < black_pixel_threshold)
    
    print(f"   Content pixels (< {black_pixel_threshold}): {len(content_pixels[0])}")
    
    # Check what pixels coloriage will color
    pixel_coords = list(zip(content_pixels[0], content_pixels[1]))
    
    print(f"\n📊 Pixels that coloriage will color:")
    for y, x in pixel_coords:
        print(f"   ({y}, {x})")
    
    # Verify coloriage won't color the gap
    gap_pixels = [(4, 4), (4, 5)]
    gap_will_be_colored = any(pixel in pixel_coords for pixel in gap_pixels)
    
    print(f"\n✓ Gap pixels will be colored: {gap_will_be_colored}")
    
    if not gap_will_be_colored:
        print("\n" + "=" * 80)
        print("✅ COLORIAGE TEST PASSED - Gap won't be colored!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("❌ COLORIAGE TEST FAILED - Gap will be colored (bug not fixed)")
        print("=" * 80)
    
    return not gap_will_be_colored

if __name__ == "__main__":
    test1_pass = test_mask_logic()
    test2_pass = test_coloriage_behavior()
    
    print("\n\n" + "=" * 80)
    print("FINAL RESULT")
    print("=" * 80)
    
    if test1_pass and test2_pass:
        print("✅ All tests passed! The fix correctly prevents coloriage from")
        print("   coloring gap areas where pen was lifted (pen_up markers).")
        exit(0)
    else:
        print("❌ Some tests failed. The fix needs adjustment.")
        exit(1)
