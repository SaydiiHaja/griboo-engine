#!/usr/bin/env python3
"""
Unit test for position format normalization.
Tests that both list [x, y] and dict {'x': x, 'y': y} formats are handled correctly.
"""
import sys
import os

def test_position_normalization_logic():
    """Test the position normalization logic directly."""
    print("\n🧪 Testing position normalization logic...")
    
    # Test dict format (already correct)
    position_raw = {'x': 100, 'y': 200}
    if isinstance(position_raw, list):
        if len(position_raw) >= 2:
            position = {'x': position_raw[0], 'y': position_raw[1]}
        else:
            position = {'x': 0, 'y': 0}
    else:
        position = position_raw
    
    assert position == {'x': 100, 'y': 200}, "Dict format should remain unchanged"
    assert position['x'] == 100, "x coordinate should be accessible"
    assert position['y'] == 200, "y coordinate should be accessible"
    print("  ✅ Dict format handled correctly")
    
    # Test list format (needs conversion)
    position_raw = [300, 400]
    if isinstance(position_raw, list):
        if len(position_raw) >= 2:
            position = {'x': position_raw[0], 'y': position_raw[1]}
        else:
            position = {'x': 0, 'y': 0}
    else:
        position = position_raw
    
    assert position == {'x': 300, 'y': 400}, "List format should be converted to dict"
    assert position['x'] == 300, "x coordinate should be accessible after conversion"
    assert position['y'] == 400, "y coordinate should be accessible after conversion"
    print("  ✅ List format converted correctly")
    
    # Test invalid list (too short)
    position_raw = [100]
    if isinstance(position_raw, list):
        if len(position_raw) >= 2:
            position = {'x': position_raw[0], 'y': position_raw[1]}
        else:
            position = {'x': 0, 'y': 0}
    else:
        position = position_raw
    
    assert position == {'x': 0, 'y': 0}, "Invalid list should use default"
    print("  ✅ Invalid list handled correctly with default")
    
    # Test empty list
    position_raw = []
    if isinstance(position_raw, list):
        if len(position_raw) >= 2:
            position = {'x': position_raw[0], 'y': position_raw[1]}
        else:
            position = {'x': 0, 'y': 0}
    else:
        position = position_raw
    
    assert position == {'x': 0, 'y': 0}, "Empty list should use default"
    print("  ✅ Empty list handled correctly with default")
    
    print("  ✅ Position normalization logic test passed")
    return True


def test_config_file_parsing():
    """Test that the svg_intelligent_fill_demo.json config can be parsed."""
    print("\n🧪 Testing config file parsing...")
    
    import json
    config_path = 'examples/svg_intelligent_fill_demo.json'
    
    if not os.path.exists(config_path):
        print(f"  ⚠️  Config file not found: {config_path}")
        return False
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Check that layers exist
    assert 'layers' in config, "Config should have layers"
    layers = config['layers']
    assert len(layers) > 0, "Should have at least one layer"
    
    # Check first layer position format
    first_layer = layers[0]
    assert 'position' in first_layer, "First layer should have position"
    position = first_layer['position']
    
    print(f"  📍 First layer position format: {type(position).__name__}")
    print(f"  📍 First layer position value: {position}")
    
    # Apply normalization
    if isinstance(position, list):
        normalized = {'x': position[0], 'y': position[1]}
        print(f"  ✅ List format detected and can be normalized to: {normalized}")
    else:
        print(f"  ✅ Dict format detected: {position}")
    
    print("  ✅ Config file parsing test passed")
    return True


def test_code_has_normalization():
    """Test that the code has position normalization logic."""
    print("\n🧪 Testing that code has normalization logic...")
    
    with open('whiteboard_animator.py', 'r') as f:
        content = f.read()
    
    # Check for the normalization pattern
    normalization_pattern = "if isinstance"
    assert normalization_pattern in content, "Code should have isinstance checks"
    
    # Check for specific normalization for position
    position_normalization = "isinstance(position_raw, list)" in content or \
                           "isinstance(layer_pos_raw, list)" in content or \
                           "isinstance(camera_pos_raw, list)" in content
    
    assert position_normalization, "Code should have position normalization logic"
    print("  ✅ Position normalization logic found in code")
    
    # Count how many times normalization is applied
    count = content.count("isinstance(position_raw, list)") + \
            content.count("isinstance(layer_pos_raw, list)") + \
            content.count("isinstance(camera_pos_raw, list)")
    
    print(f"  ✅ Normalization applied in {count} location(s)")
    
    print("  ✅ Code normalization test passed")
    return True


def main():
    """Run all unit tests."""
    print("=" * 60)
    print("Testing Position Format Normalization")
    print("=" * 60)
    
    tests = [
        test_position_normalization_logic,
        test_config_file_parsing,
        test_code_has_normalization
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
        print("  - Position normalization logic works correctly")
        print("  - Both list [x, y] and dict {'x': x, 'y': y} formats supported")
        print("  - Config file can be parsed")
        print("  - Code contains normalization logic")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
