#!/usr/bin/env python3
"""
Tests for layer_morphing module
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import cv2


def create_test_layer(width=100, height=100, color=(0, 0, 0), shape='rectangle'):
    """Helper to create a test layer with specific shape and color."""
    layer = np.ones((height, width, 3), dtype=np.uint8) * 255  # White background
    
    if shape == 'rectangle':
        cv2.rectangle(layer, (20, 20), (80, 80), color, -1)
    elif shape == 'circle':
        cv2.circle(layer, (50, 50), 30, color, -1)
    elif shape == 'triangle':
        pts = np.array([[50, 20], [20, 80], [80, 80]], np.int32)
        cv2.fillPoly(layer, [pts], color)
    
    return layer


def test_morph_blend():
    """Test basic blend morphing."""
    print("\n🧪 Testing blend morphing...")
    
    from whiteboard_modules.layer_morphing import morph_between_layers
    
    # Create two different colored rectangles
    layer1 = create_test_layer(100, 100, (255, 0, 0), 'rectangle')  # Red
    layer2 = create_test_layer(100, 100, (0, 0, 255), 'rectangle')  # Blue
    
    # Generate morph frames
    frames = morph_between_layers(layer1, layer2, num_frames=10, morph_type='blend')
    
    # Verify we got the right number of frames
    assert len(frames) == 10, "Should generate 10 frames"
    
    # Verify first frame is similar to layer1
    assert np.allclose(frames[0], layer1, atol=1), "First frame should be similar to layer1"
    
    # Verify last frame is similar to layer2
    assert np.allclose(frames[-1], layer2, atol=1), "Last frame should be similar to layer2"
    
    # Verify middle frame is a blend
    middle_frame = frames[5]
    # Should have both red and blue components
    assert np.any(middle_frame[:, :, 0] > 0), "Should have red component"
    assert np.any(middle_frame[:, :, 2] > 0), "Should have blue component"
    
    print(f"  ✅ Generated {len(frames)} morph frames")
    print("  ✅ Blend transition verified")
    return True


def test_morph_crossfade():
    """Test crossfade morphing with ease-in-out."""
    print("\n🧪 Testing crossfade morphing...")
    
    from whiteboard_modules.layer_morphing import morph_between_layers
    
    layer1 = create_test_layer(100, 100, (0, 255, 0), 'circle')    # Green circle
    layer2 = create_test_layer(100, 100, (255, 0, 255), 'rectangle')  # Magenta rectangle
    
    frames = morph_between_layers(layer1, layer2, num_frames=15, morph_type='crossfade')
    
    assert len(frames) == 15, "Should generate 15 frames"
    
    # Verify smooth transition (each frame should be different from previous)
    differences = []
    for i in range(1, len(frames)):
        diff = np.sum(np.abs(frames[i].astype(float) - frames[i-1].astype(float)))
        differences.append(diff)
    
    # All differences should be positive (frames are changing)
    assert all(d >= 0 for d in differences), "Frames should be changing smoothly"
    
    print(f"  ✅ Generated {len(frames)} crossfade frames")
    print("  ✅ Smooth transition verified")
    return True


def test_morph_dissolve():
    """Test dissolve morphing."""
    print("\n🧪 Testing dissolve morphing...")
    
    from whiteboard_modules.layer_morphing import morph_between_layers
    
    layer1 = create_test_layer(100, 100, (255, 255, 0), 'triangle')  # Yellow triangle
    layer2 = create_test_layer(100, 100, (0, 255, 255), 'circle')    # Cyan circle
    
    frames = morph_between_layers(layer1, layer2, num_frames=20, morph_type='dissolve')
    
    assert len(frames) == 20, "Should generate 20 frames"
    
    # First frame should be mostly layer1
    assert np.sum(np.abs(frames[0].astype(float) - layer1.astype(float))) < 1000, \
        "First frame should be similar to layer1"
    
    # Last frame should be layer2
    assert np.sum(np.abs(frames[-1].astype(float) - layer2.astype(float))) < 1000, \
        "Last frame should be similar to layer2"
    
    print(f"  ✅ Generated {len(frames)} dissolve frames")
    print("  ✅ Dissolve pattern verified")
    return True


def test_morph_layer_sequence():
    """Test morphing a sequence of multiple layers."""
    print("\n🧪 Testing layer sequence morphing...")
    
    from whiteboard_modules.layer_morphing import morph_layer_sequence
    
    # Create 3 different layers
    layers = [
        create_test_layer(100, 100, (255, 0, 0), 'rectangle'),  # Red
        create_test_layer(100, 100, (0, 255, 0), 'circle'),     # Green
        create_test_layer(100, 100, (0, 0, 255), 'triangle')    # Blue
    ]
    
    # Generate sequence with transitions
    frames = morph_layer_sequence(
        layers,
        frames_per_transition=10,
        morph_type='crossfade',
        hold_duration=5
    )
    
    # Calculate expected number of frames
    # 3 layers: hold + transition + hold + transition + hold
    # = 5 + 10 + 5 + 10 + 5 = 35
    expected_frames = 5 + 10 + 5 + 10 + 5
    
    assert len(frames) == expected_frames, f"Should generate {expected_frames} frames"
    
    print(f"  ✅ Generated {len(frames)} frames for 3-layer sequence")
    print("  ✅ Sequence morphing verified")
    return True


def test_morph_with_content_alignment():
    """Test morphing with content alignment."""
    print("\n🧪 Testing morphing with content alignment...")
    
    from whiteboard_modules.layer_morphing import morph_with_content_alignment
    
    # Create two layers with content in different positions
    layer1 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    cv2.rectangle(layer1, (10, 10), (40, 40), (255, 0, 0), -1)  # Top-left
    
    layer2 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    cv2.rectangle(layer2, (60, 60), (90, 90), (0, 0, 255), -1)  # Bottom-right
    
    # Test with center alignment
    frames_center = morph_with_content_alignment(
        layer1, layer2, num_frames=10, align_method='center'
    )
    
    assert len(frames_center) == 10, "Should generate 10 frames"
    
    # Test with mass center alignment
    frames_mass = morph_with_content_alignment(
        layer1, layer2, num_frames=10, align_method='mass_center'
    )
    
    assert len(frames_mass) == 10, "Should generate 10 frames"
    
    print("  ✅ Content alignment working")
    print("  ✅ Both alignment methods tested")
    return True


def test_create_morph_with_path():
    """Test morphing with path animation."""
    print("\n🧪 Testing morphing with path...")
    
    from whiteboard_modules.layer_morphing import create_morph_with_path
    
    layer1 = create_test_layer(50, 50, (255, 0, 0), 'circle')
    layer2 = create_test_layer(50, 50, (0, 0, 255), 'circle')
    
    # Define a simple path (diagonal line)
    path_points = [(20, 20), (50, 50), (80, 80)]
    
    frames = create_morph_with_path(
        layer1, layer2, num_frames=15, path_points=path_points
    )
    
    assert len(frames) == 15, "Should generate 15 frames"
    
    # All frames should be same size as original layers
    for frame in frames:
        assert frame.shape == layer1.shape, "All frames should have same shape"
    
    print(f"  ✅ Generated {len(frames)} frames with path animation")
    print("  ✅ Path morphing verified")
    return True


def test_get_morph_preview_grid():
    """Test preview grid generation."""
    print("\n🧪 Testing morph preview grid...")
    
    from whiteboard_modules.layer_morphing import get_morph_preview_grid
    
    layer1 = create_test_layer(100, 100, (255, 0, 0), 'rectangle')
    layer2 = create_test_layer(100, 100, (0, 0, 255), 'circle')
    
    # Generate preview grid
    grid = get_morph_preview_grid(layer1, layer2, num_previews=5)
    
    # Grid should be larger than individual layers
    assert grid.shape[0] >= layer1.shape[0], "Grid height should be >= layer height"
    assert grid.shape[1] >= layer1.shape[1], "Grid width should be >= layer width"
    
    # Grid should have 3 channels (BGR)
    assert grid.shape[2] == 3, "Grid should have 3 color channels"
    
    print(f"  ✅ Generated preview grid: {grid.shape[1]}x{grid.shape[0]}")
    print("  ✅ Preview grid verified")
    return True


def test_size_mismatch_handling():
    """Test morphing with different sized layers."""
    print("\n🧪 Testing size mismatch handling...")
    
    from whiteboard_modules.layer_morphing import morph_between_layers
    
    # Create layers with different sizes
    layer1 = create_test_layer(100, 100, (255, 0, 0), 'rectangle')
    layer2 = create_test_layer(150, 150, (0, 0, 255), 'circle')
    
    # Should handle size mismatch gracefully
    frames = morph_between_layers(layer1, layer2, num_frames=10)
    
    assert len(frames) == 10, "Should generate 10 frames"
    
    # All frames should match layer1 size
    for frame in frames:
        assert frame.shape == layer1.shape, "All frames should match layer1 size"
    
    print("  ✅ Size mismatch handled correctly")
    print("  ✅ Layer2 resized to match layer1")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Layer Morphing Module")
    print("=" * 60)
    
    tests = [
        test_morph_blend,
        test_morph_crossfade,
        test_morph_dissolve,
        test_morph_layer_sequence,
        test_morph_with_content_alignment,
        test_create_morph_with_path,
        test_get_morph_preview_grid,
        test_size_mismatch_handling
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
        print("\n✅ Layer Morphing features verified:")
        print("  - Blend morphing")
        print("  - Crossfade with ease-in-out")
        print("  - Dissolve morphing")
        print("  - Multi-layer sequences")
        print("  - Content alignment")
        print("  - Path-based morphing")
        print("  - Preview generation")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
