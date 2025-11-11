"""
Test to verify the intelligent cache fix for shape mismatch bug.
This test verifies that the get_mask_3ch and get_hand_crop methods
correctly handle different-sized crops without causing broadcasting errors.
"""

import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from intelligent_cache import AnimationCache

def test_mask_3ch_with_different_shapes():
    """Test that get_mask_3ch correctly handles masks with different shapes."""
    cache = AnimationCache()
    
    # Create two masks with different shapes
    mask1 = np.ones((100, 100), dtype=np.float32) * 0.5
    mask2 = np.ones((200, 200), dtype=np.float32) * 0.5
    
    # Get 3-channel versions
    mask1_3ch = cache.get_mask_3ch(mask1)
    mask2_3ch = cache.get_mask_3ch(mask2)
    
    # Verify shapes are correct
    assert mask1_3ch.shape == (100, 100, 3), f"Expected (100, 100, 3), got {mask1_3ch.shape}"
    assert mask2_3ch.shape == (200, 200, 3), f"Expected (200, 200, 3), got {mask2_3ch.shape}"
    
    print("✅ Test 1 passed: get_mask_3ch handles different shapes correctly")


def test_mask_3ch_cache_with_same_id():
    """Test that cache correctly differentiates masks with same id but different shapes."""
    cache = AnimationCache()
    
    # Create a larger array and slice it twice to potentially get same memory address
    large_array = np.ones((500, 500), dtype=np.float32) * 0.5
    
    # Create two different-sized slices (might have same id due to numpy optimization)
    mask1 = large_array[:100, :100]
    mask2 = large_array[:200, :200]
    
    # Get 3-channel versions
    mask1_3ch = cache.get_mask_3ch(mask1)
    mask2_3ch = cache.get_mask_3ch(mask2)
    
    # Verify shapes are correct even if ids might match
    assert mask1_3ch.shape == (100, 100, 3), f"Expected (100, 100, 3), got {mask1_3ch.shape}"
    assert mask2_3ch.shape == (200, 200, 3), f"Expected (200, 200, 3), got {mask2_3ch.shape}"
    
    print("✅ Test 2 passed: Cache correctly handles potentially reused memory addresses")


def test_hand_crop_with_varying_positions():
    """Test that get_hand_crop works correctly with varying positions."""
    cache = AnimationCache()
    
    # Create a mock hand image and mask
    hand = np.random.randint(0, 255, (312, 284, 3), dtype=np.uint8)
    hand_mask_inv = np.random.random((312, 284)).astype(np.float32)
    
    # Test with different positions
    img_ht, img_wd = 800, 800
    hand_ht, hand_wd = hand.shape[0], hand.shape[1]
    
    test_positions = [
        (0, 0),      # Top-left corner
        (488, 0),    # Near bottom
        (505, 0),    # Even closer to bottom (would trigger old bug)
        (700, 0),    # Very close to bottom
        (0, 516),    # Near right edge
    ]
    
    for coord_y, coord_x in test_positions:
        result = cache.get_hand_crop(
            hand, hand_mask_inv,
            coord_x, coord_y,
            hand_ht, hand_wd,
            img_ht, img_wd
        )
        
        # Verify that slice dimensions match crop dimensions
        y_slice = result['y_slice']
        x_slice = result['x_slice']
        crop_ht = result['crop_ht']
        crop_wd = result['crop_wd']
        
        # Calculate expected slice size
        expected_height = y_slice.stop - y_slice.start
        expected_width = x_slice.stop - x_slice.start
        
        assert crop_ht == expected_height, \
            f"Position ({coord_y}, {coord_x}): crop_ht={crop_ht} but slice height={expected_height}"
        assert crop_wd == expected_width, \
            f"Position ({coord_y}, {coord_x}): crop_wd={crop_wd} but slice width={expected_width}"
        
        # Verify that crop shapes match
        assert result['hand_crop'].shape[:2] == (crop_ht, crop_wd), \
            f"Position ({coord_y}, {coord_x}): hand_crop shape mismatch"
        assert result['mask_crop'].shape == (crop_ht, crop_wd), \
            f"Position ({coord_y}, {coord_x}): mask_crop shape mismatch"
    
    print(f"✅ Test 3 passed: get_hand_crop works correctly for {len(test_positions)} positions")


def test_broadcasting_compatibility():
    """Test that cached results can be used in broadcasting operations."""
    cache = AnimationCache()
    
    # Create a mock scenario similar to draw_hand_on_img
    drawing = np.ones((800, 800, 3), dtype=np.uint8) * 255
    hand = np.random.randint(0, 255, (312, 284, 3), dtype=np.uint8)
    hand_mask_inv = np.random.random((312, 284)).astype(np.float32)
    
    # Test position that would trigger the old bug
    coord_x, coord_y = 0, 505
    img_ht, img_wd = 800, 800
    hand_ht, hand_wd = hand.shape[0], hand.shape[1]
    
    # Get crop info from cache
    crop_info = cache.get_hand_crop(
        hand, hand_mask_inv,
        coord_x, coord_y,
        hand_ht, hand_wd,
        img_ht, img_wd
    )
    
    hand_cropped = crop_info['hand_crop']
    hand_mask_inv_cropped = crop_info['mask_crop']
    y_slice = crop_info['y_slice']
    x_slice = crop_info['x_slice']
    
    # Get 3-channel mask
    hand_mask_inv_3ch = cache.get_mask_3ch(hand_mask_inv_cropped)
    
    # This operation should NOT raise a broadcasting error
    try:
        drawing[y_slice, x_slice] = (
            drawing[y_slice, x_slice] * hand_mask_inv_3ch + hand_cropped
        )
        print("✅ Test 4 passed: Broadcasting operation works without errors")
    except ValueError as e:
        print(f"❌ Test 4 failed: Broadcasting error - {e}")
        raise


def run_all_tests():
    """Run all cache fix tests."""
    print("\n" + "="*60)
    print("Running intelligent_cache fix tests")
    print("="*60 + "\n")
    
    test_mask_3ch_with_different_shapes()
    test_mask_3ch_cache_with_same_id()
    test_hand_crop_with_varying_positions()
    test_broadcasting_compatibility()
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()
