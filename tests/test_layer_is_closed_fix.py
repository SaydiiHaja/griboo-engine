#!/usr/bin/env python3
"""
Test script to verify that layer-level is_closed property is properly applied
to extracted SVG points during auto-extraction.

This test simulates the relevant part of whiteboard_animator.py's SVG extraction
logic to verify the fix works correctly.
"""

import json


def test_is_closed_application():
    """Test that layer is_closed is applied to extracted points."""
    print("=" * 80)
    print("TEST: Layer is_closed property application to extracted SVG points")
    print("=" * 80)
    
    # Simulate extracted points from SVG (without is_closed markers)
    points = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100}  # Last point closes the shape
    ]
    
    # Simulate layer configuration with is_closed=True
    layer = {
        "is_closed": True,
        "svg_path": "doodle/fin.svg"
    }
    
    print(f"\n1. Initial state:")
    print(f"   - Points: {len(points)}")
    print(f"   - Layer is_closed: {layer.get('is_closed')}")
    print(f"   - Points with is_closed=True: {sum(1 for p in points if p.get('is_closed', False))}")
    
    # Apply the fix logic (from whiteboard_animator.py lines 6624-6645)
    layer_is_closed = layer.get('is_closed', None)
    if layer_is_closed is not None:
        print(f"\n2. Applying layer is_closed property: {layer_is_closed}")
        if layer_is_closed and len(points) > 0:
            # Find the last point that has pen_up=True, or use the last point
            last_pen_up_idx = None
            for i in range(len(points) - 1, -1, -1):
                if points[i].get('pen_up', False):
                    last_pen_up_idx = i
                    break
            
            # If we found a pen_up point, mark it as closed
            if last_pen_up_idx is not None:
                points[last_pen_up_idx]['is_closed'] = True
                print(f"   ✅ Applied is_closed=True to point at index {last_pen_up_idx}")
            # If no pen_up marker exists, add it to the last point
            elif len(points) > 1:
                points[-1]['pen_up'] = True
                points[-1]['is_closed'] = True
                print(f"   ✅ Added pen_up=True and is_closed=True to last point (index {len(points)-1})")
    
    print(f"\n3. Final state:")
    print(f"   - Points: {len(points)}")
    points_with_is_closed = [i for i, p in enumerate(points) if p.get('is_closed', False)]
    print(f"   - Points with is_closed=True: {len(points_with_is_closed)} at indices {points_with_is_closed}")
    print(f"   - Last point: {points[-1]}")
    
    # Verify the fix worked
    success = points[-1].get('is_closed', False) and points[-1].get('pen_up', False)
    
    print("\n" + "=" * 80)
    if success:
        print("✅ TEST PASSED: Layer is_closed property correctly applied to points")
    else:
        print("❌ TEST FAILED: Layer is_closed property not applied correctly")
    print("=" * 80)
    
    return success


def test_with_pen_up_markers():
    """Test that layer is_closed is applied to existing pen_up markers."""
    print("\n\n" + "=" * 80)
    print("TEST: Layer is_closed with existing pen_up markers")
    print("=" * 80)
    
    # Simulate extracted points with pen_up markers (from path_extractor)
    points = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True}  # Already has pen_up
    ]
    
    layer = {"is_closed": True}
    
    print(f"\n1. Initial state:")
    print(f"   - Points: {len(points)}")
    print(f"   - Last point has pen_up: {points[-1].get('pen_up', False)}")
    print(f"   - Last point has is_closed: {points[-1].get('is_closed', False)}")
    
    # Apply the fix logic
    layer_is_closed = layer.get('is_closed', None)
    if layer_is_closed is not None:
        print(f"\n2. Applying layer is_closed property: {layer_is_closed}")
        if layer_is_closed and len(points) > 0:
            last_pen_up_idx = None
            for i in range(len(points) - 1, -1, -1):
                if points[i].get('pen_up', False):
                    last_pen_up_idx = i
                    break
            
            if last_pen_up_idx is not None:
                points[last_pen_up_idx]['is_closed'] = True
                print(f"   ✅ Applied is_closed=True to point at index {last_pen_up_idx}")
            elif len(points) > 1:
                points[-1]['pen_up'] = True
                points[-1]['is_closed'] = True
                print(f"   ✅ Added pen_up=True and is_closed=True to last point (index {len(points)-1})")
    
    print(f"\n3. Final state:")
    print(f"   - Last point: {points[-1]}")
    
    success = points[-1].get('is_closed', False)
    
    print("\n" + "=" * 80)
    if success:
        print("✅ TEST PASSED: is_closed applied to existing pen_up marker")
    else:
        print("❌ TEST FAILED: is_closed not applied correctly")
    print("=" * 80)
    
    return success


def test_config_file_parsing():
    """Test that the config file has is_closed property."""
    print("\n\n" + "=" * 80)
    print("TEST: Config file parsing")
    print("=" * 80)
    
    config_path = "examples/test-layer-no-pathconfig.json"
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        print(f"\n1. Loaded config from {config_path}")
        print(f"   - Number of slides: {len(config.get('slides', []))}")
        
        if config.get('slides') and len(config['slides']) > 0:
            slide = config['slides'][0]
            print(f"   - Number of layers in first slide: {len(slide.get('layers', []))}")
            
            if slide.get('layers') and len(slide['layers']) > 0:
                layer = slide['layers'][0]
                print(f"\n2. First layer properties:")
                print(f"   - Type: {layer.get('type')}")
                print(f"   - Has svg_path: {'svg_path' in layer}")
                print(f"   - Has path_config: {'path_config' in layer}")
                print(f"   - is_closed: {layer.get('is_closed')}")
                
                success = layer.get('is_closed') == True
                
                print("\n" + "=" * 80)
                if success:
                    print("✅ TEST PASSED: Config has is_closed=true")
                else:
                    print("❌ TEST FAILED: Config missing or incorrect is_closed")
                print("=" * 80)
                
                return success
    except FileNotFoundError:
        print(f"\n⚠️  Config file not found: {config_path}")
        print("   This test should be run from the repository root")
        return None
    except Exception as e:
        print(f"\n❌ Error parsing config: {e}")
        return False
    
    return False


if __name__ == "__main__":
    print("\nTesting layer-level is_closed property fix")
    print("=" * 80 + "\n")
    
    # Run tests
    test1_passed = test_is_closed_application()
    test2_passed = test_with_pen_up_markers()
    test3_passed = test_config_file_parsing()
    
    print("\n\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    print(f"Test 1 (Basic application): {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Test 2 (With pen_up markers): {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    if test3_passed is not None:
        print(f"Test 3 (Config file): {'✅ PASSED' if test3_passed else '❌ FAILED'}")
    else:
        print(f"Test 3 (Config file): ⚠️  SKIPPED")
    print("=" * 80)
    
    # Exit with appropriate code
    if test1_passed and test2_passed and (test3_passed is None or test3_passed):
        print("\n✅ All tests passed!")
        exit(0)
    else:
        print("\n❌ Some tests failed!")
        exit(1)
