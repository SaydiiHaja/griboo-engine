#!/usr/bin/env python3
"""
Tests for intelligent_eraser module
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import cv2


def create_test_layer(width=100, height=100, content_region=None):
    """Helper to create a test layer with optional content."""
    layer = np.ones((height, width, 3), dtype=np.uint8) * 255  # White background
    
    if content_region:
        x, y, w, h = content_region
        layer[y:y+h, x:x+w] = [0, 0, 0]  # Black content
    
    return layer


def test_detect_content_overlap():
    """Test content overlap detection."""
    print("\n🧪 Testing content overlap detection...")
    
    # Import the function
    from whiteboard_modules.intelligent_eraser import detect_content_overlap
    
    # Create test layers
    layer1 = create_test_layer(100, 100, (20, 20, 30, 30))
    layer2 = create_test_layer(100, 100, (35, 35, 30, 30))  # Overlaps with layer1
    layer3 = create_test_layer(100, 100, (70, 70, 20, 20))  # No overlap
    
    # Test overlap detection
    overlap = detect_content_overlap(layer1, [layer2, layer3])
    
    # Verify overlap is detected
    assert np.any(overlap), "Should detect overlap between layer1 and layer2"
    
    # Count overlapping pixels
    overlap_count = np.sum(overlap)
    print(f"  ✅ Detected {overlap_count} overlapping pixels")
    
    # Test with no overlap
    overlap_no = detect_content_overlap(layer1, [layer3])
    assert not np.any(overlap_no), "Should not detect overlap"
    print("  ✅ Correctly identified no overlap case")
    
    return True


def test_suggest_pre_erase():
    """Test pre-erase suggestion."""
    print("\n🧪 Testing pre-erase suggestions...")
    
    from whiteboard_modules.intelligent_eraser import suggest_pre_erase, detect_content_overlap
    
    # Create a layer with multiple regions
    layer = create_test_layer(100, 100)
    layer[10:20, 10:20] = [0, 0, 0]  # Region 1
    layer[50:70, 50:70] = [0, 0, 0]  # Region 2
    layer[80:90, 80:90] = [0, 0, 0]  # Region 3
    
    # Create an overlap mask (protect region 2)
    overlap_mask = np.zeros((100, 100), dtype=bool)
    overlap_mask[50:70, 50:70] = True
    
    # Get suggestions
    suggestions = suggest_pre_erase(layer, overlap_mask, min_region_size=50)
    
    print(f"  📊 Found {suggestions['total_regions']} erasable regions")
    print(f"  📊 Total erasable pixels: {suggestions['total_erasable_pixels']}")
    print(f"  📊 Safe erase percentage: {suggestions['safe_erase_percentage']:.1f}%")
    
    # Should find regions 1 and 3 (not region 2 which is protected)
    assert suggestions['total_regions'] >= 2, "Should find at least 2 safe regions"
    
    print("  ✅ Pre-erase suggestions generated successfully")
    return True


def test_layer_specific_erase():
    """Test layer-specific erasing."""
    print("\n🧪 Testing layer-specific erase...")
    
    from whiteboard_modules.intelligent_eraser import apply_layer_specific_erase
    
    # Create test layers
    layer1_img = create_test_layer(100, 100, (20, 20, 30, 30))
    layer2_img = create_test_layer(100, 100, (50, 50, 30, 30))
    
    layers = [
        {'id': 'layer1', 'image': layer1_img},
        {'id': 'layer2', 'image': layer2_img}
    ]
    
    # Erase only on layer1
    erase_coords = [(30, 30), (35, 35)]
    updated = apply_layer_specific_erase(layers, ['layer1'], erase_coords, erase_radius=5)
    
    # Verify layer1 was modified
    assert not np.array_equal(updated[0]['image'], layer1_img), "Layer1 should be modified"
    
    # Verify layer2 was not modified
    assert np.array_equal(updated[1]['image'], layer2_img), "Layer2 should not be modified"
    
    print("  ✅ Layer-specific erase works correctly")
    return True


def test_create_erase_mask():
    """Test erase mask creation."""
    print("\n🧪 Testing erase mask creation...")
    
    from whiteboard_modules.intelligent_eraser import create_erase_mask
    
    # Create mask with protected regions
    mask = create_erase_mask(
        (100, 100),
        protected_regions=[(20, 20, 30, 30)],
        allow_regions=None
    )
    
    # Verify mask shape
    assert mask.shape == (100, 100), "Mask should have correct shape"
    
    # Verify protected region
    assert np.all(mask[20:50, 20:50] == 0), "Protected region should be 0"
    
    # Verify non-protected region
    assert np.all(mask[60:80, 60:80] == 255), "Non-protected region should be 255"
    
    print("  ✅ Erase mask created successfully")
    return True


def test_erase_with_mask():
    """Test erasing with mask."""
    print("\n🧪 Testing erase with mask...")
    
    from whiteboard_modules.intelligent_eraser import erase_with_mask, create_erase_mask
    
    # Create test image
    image = create_test_layer(100, 100, (10, 10, 80, 80))
    
    # Create mask that protects left half
    mask = create_erase_mask((100, 100), protected_regions=[(0, 0, 50, 100)])
    
    # Try to erase on both sides
    erase_coords = [(25, 50), (75, 50)]  # Left and right
    
    result = erase_with_mask(image, erase_coords, mask, erase_radius=10)
    
    # Check that only right side was erased
    # Left side (protected) should still have black content
    assert np.any(result[45:55, 20:30] < 250), "Protected area should still have content"
    
    # Right side should have white (erased)
    assert np.all(result[45:55, 70:80] == 255), "Unprotected area should be erased"
    
    print("  ✅ Erase with mask respects protection zones")
    return True


def test_analyze_erase_impact():
    """Test erase impact analysis."""
    print("\n🧪 Testing erase impact analysis...")
    
    from whiteboard_modules.intelligent_eraser import analyze_erase_impact
    
    # Create test layer
    layer = create_test_layer(100, 100, (20, 20, 60, 60))
    
    # Analyze impact of erasing
    erase_coords = [(40, 40), (50, 50), (60, 60)]
    impact = analyze_erase_impact(layer, erase_coords, erase_radius=10)
    
    print(f"  📊 Total content pixels: {impact['total_content_pixels']}")
    print(f"  📊 Affected pixels: {impact['affected_pixels']}")
    print(f"  📊 Content loss: {impact['content_loss_percentage']:.1f}%")
    
    assert impact['total_content_pixels'] > 0, "Should detect content"
    assert impact['affected_pixels'] > 0, "Should detect affected pixels"
    assert 0 <= impact['content_loss_percentage'] <= 100, "Percentage should be in range"
    
    print("  ✅ Impact analysis calculated successfully")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Intelligent Eraser Module")
    print("=" * 60)
    
    tests = [
        test_detect_content_overlap,
        test_suggest_pre_erase,
        test_layer_specific_erase,
        test_create_erase_mask,
        test_erase_with_mask,
        test_analyze_erase_impact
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
        print("\n✅ Intelligent Eraser features verified:")
        print("  - Content overlap detection")
        print("  - Pre-erase suggestions")
        print("  - Layer-specific erasing")
        print("  - Erase mask functionality")
        print("  - Impact analysis")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
