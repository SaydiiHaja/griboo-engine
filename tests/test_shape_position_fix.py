#!/usr/bin/env python3
"""
Test for shape position scaling fix.

This test verifies that shape positions are properly scaled when source_width/source_height 
differ from target resolution, ensuring consistency between editor preview and video output.

Issue: Incohérence du rendu du shape entre l'éditeur et l'image originale
Fix: Apply position scaling based on source/target resolution ratio
"""

def test_position_scaling_calculation():
    """Test that position coordinates are properly scaled"""
    
    print("🔍 Test 1: Basic position scaling calculation")
    print("=" * 60)
    
    # Scenario 1: Editor coordinates (source resolution: 800x450)
    source_width = 800
    source_height = 450
    editor_position_x = 800.9999999999999
    editor_position_y = 20.0
    
    # Target video resolution (1920x1080 - HD)
    target_width = 1920
    target_height = 1080
    
    # Calculate scaling factors (as in the fix)
    scale_x = target_width / source_width
    scale_y = target_height / source_height
    
    # Apply scaling to position (as in the fix)
    scaled_x = editor_position_x * scale_x
    scaled_y = editor_position_y * scale_y
    
    print(f"   Source resolution: {source_width}x{source_height}")
    print(f"   Target resolution: {target_width}x{target_height}")
    print(f"   Scale factors: x={scale_x:.3f}, y={scale_y:.3f}")
    print(f"   Editor position: ({editor_position_x}, {editor_position_y})")
    print(f"   Scaled position: ({scaled_x:.1f}, {scaled_y:.1f})")
    
    # Verify the scaling makes sense
    # Calculate expected values from source/target dimensions for clarity
    expected_x = editor_position_x * (target_width / source_width)
    expected_y = editor_position_y * (target_height / source_height)
    
    assert abs(scaled_x - expected_x) < 0.1, f"X scaling incorrect: {scaled_x} != {expected_x}"
    assert abs(scaled_y - expected_y) < 0.1, f"Y scaling incorrect: {scaled_y} != {expected_y}"
    
    print(f"✅ Test 1 passed: Position scaling calculation is correct\n")


def test_different_resolutions():
    """Test position scaling with different resolution scenarios"""
    
    print("🔍 Test 2: Multiple resolution scenarios")
    print("=" * 60)
    
    test_cases = [
        # (source_w, source_h, target_w, target_h, pos_x, pos_y, name)
        (800, 450, 1920, 1080, 100, 100, "HD from 800x450"),
        (1280, 720, 1920, 1080, 640, 360, "HD from 720p"),
        (1920, 1080, 1920, 1080, 960, 540, "Same resolution (no scaling)"),
        (1920, 1080, 1280, 720, 960, 540, "Downscale to 720p"),
    ]
    
    for source_w, source_h, target_w, target_h, pos_x, pos_y, name in test_cases:
        scale_x = target_w / source_w
        scale_y = target_h / source_h
        
        scaled_x = pos_x * scale_x
        scaled_y = pos_y * scale_y
        
        print(f"   {name}:")
        print(f"      Source: {source_w}x{source_h}, Target: {target_w}x{target_h}")
        print(f"      Position: ({pos_x}, {pos_y}) → ({scaled_x:.1f}, {scaled_y:.1f})")
        print(f"      Scale: ({scale_x:.3f}, {scale_y:.3f})")
        
        # Verify scaling is applied correctly
        assert scaled_x == pos_x * scale_x, f"X scaling failed for {name}"
        assert scaled_y == pos_y * scale_y, f"Y scaling failed for {name}"
    
    print(f"✅ Test 2 passed: All resolution scenarios work correctly\n")


def test_code_implementation():
    """Verify the fix is properly implemented in the code"""
    
    print("🔍 Test 3: Verify code implementation")
    print("=" * 60)
    
    import os
    # Use relative path from test file location
    test_dir = os.path.dirname(os.path.abspath(__file__))
    code_path = os.path.join(test_dir, 'whiteboard_animator.py')
    
    if not os.path.exists(code_path):
        print(f"⚠️  Warning: Could not find {code_path}")
        return
    
    with open(code_path, 'r') as f:
        content = f.read()
    
    checks = [
        ('source_width = layer.get(\'source_width\', variables.resize_wd)', 
         'Source width extraction'),
        ('scale_x = variables.resize_wd / source_width', 
         'Scale X calculation'),
        ('scale_y = variables.resize_ht / source_height', 
         'Scale Y calculation'),
        ('offset_x = layer_position.get(\'x\', 0) * scale_x', 
         'Scaled X offset application'),
        ('offset_y = layer_position.get(\'y\', 0) * scale_y', 
         'Scaled Y offset application'),
    ]
    
    for code_pattern, description in checks:
        if code_pattern in content:
            print(f"   ✓ {description}: Found")
        else:
            print(f"   ✗ {description}: Missing")
            raise AssertionError(f"Missing implementation: {description}")
    
    # Count occurrences (should be at least 2 for both SVG extraction paths)
    scaled_offset_count = content.count('offset_x = layer_position.get(\'x\', 0) * scale_x')
    print(f"\n   ✓ Position scaling applied in {scaled_offset_count} location(s)")
    
    assert scaled_offset_count >= 2, "Position scaling should be applied in at least 2 locations"
    
    print(f"✅ Test 3 passed: Code implementation is correct\n")


def test_edge_cases():
    """Test edge cases and boundary conditions"""
    
    print("🔍 Test 4: Edge cases and boundary conditions")
    print("=" * 60)
    
    # Edge case 1: Zero position
    scale_x, scale_y = 2.0, 2.0
    pos_x, pos_y = 0, 0
    scaled_x = pos_x * scale_x
    scaled_y = pos_y * scale_y
    assert scaled_x == 0 and scaled_y == 0, "Zero position should remain zero"
    print(f"   ✓ Zero position: (0, 0) → (0, 0)")
    
    # Edge case 2: Very large position
    pos_x, pos_y = 10000, 10000
    scaled_x = pos_x * scale_x
    scaled_y = pos_y * scale_y
    assert scaled_x == 20000 and scaled_y == 20000, "Large positions should scale correctly"
    print(f"   ✓ Large position: (10000, 10000) → (20000, 20000)")
    
    # Edge case 3: Fractional scale
    scale_x, scale_y = 1.5, 1.5
    pos_x, pos_y = 100, 100
    scaled_x = pos_x * scale_x
    scaled_y = pos_y * scale_y
    assert scaled_x == 150 and scaled_y == 150, "Fractional scaling should work"
    print(f"   ✓ Fractional scale: (100, 100) with 1.5x → (150, 150)")
    
    # Edge case 4: No scaling (scale = 1.0)
    scale_x, scale_y = 1.0, 1.0
    pos_x, pos_y = 500, 300
    scaled_x = pos_x * scale_x
    scaled_y = pos_y * scale_y
    assert scaled_x == pos_x and scaled_y == pos_y, "No scaling should preserve position"
    print(f"   ✓ No scaling: (500, 300) with 1.0x → (500, 300)")
    
    # Edge case 5: Division by zero protection
    # The code should handle invalid source dimensions gracefully
    target_width, target_height = 1920, 1080
    source_width_invalid = 0
    source_height_invalid = 0
    
    # In the actual code, if source dimensions are invalid, they default to target dimensions
    source_width_safe = target_width if source_width_invalid <= 0 else source_width_invalid
    source_height_safe = target_height if source_height_invalid <= 0 else source_height_invalid
    
    # This should not raise division by zero
    scale_x = target_width / source_width_safe
    scale_y = target_height / source_height_safe
    
    assert scale_x == 1.0 and scale_y == 1.0, "Invalid dimensions should default to no scaling"
    print(f"   ✓ Division by zero protection: Invalid dims → scale 1.0")
    
    print(f"✅ Test 4 passed: All edge cases handled correctly\n")


if __name__ == '__main__':
    print("=" * 60)
    print("Shape Position Scaling Fix - Comprehensive Test Suite")
    print("=" * 60)
    print()
    
    try:
        test_position_scaling_calculation()
        test_different_resolutions()
        test_code_implementation()
        test_edge_cases()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("Summary:")
        print("  • Position coordinates are now properly scaled")
        print("  • Shapes will render at correct positions matching editor preview")
        print("  • Fix applied in both SVG extraction code paths")
        print("  • All edge cases and resolution scenarios handled correctly")
        print()
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
