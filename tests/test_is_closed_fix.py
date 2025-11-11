#!/usr/bin/env python3
"""
Test script to verify that is_closed markers are properly set when extracting from SVG.

This test verifies the fix for the issue where is_closed markers were not properly
extracted when path_config was removed from layer configuration.
"""
import sys
import os

# Add docs directory to path to import path_extractor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

def test_is_closed_extraction():
    """Test that is_closed markers are properly extracted from SVG."""
    print("=" * 80)
    print("TEST: is_closed marker extraction from SVG")
    print("=" * 80)
    
    try:
        from path_extractor import extract_path_points
    except ImportError as e:
        print(f"❌ Failed to import path_extractor: {e}")
        print("Note: This test requires cv2, svgpathtools, and other dependencies")
        return False
    
    # Create a simple test SVG with closed path
    test_svg = "/tmp/test_closed_triangle.svg"
    svg_content = """<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
  <!-- Closed triangle with Z command -->
  <path d="M 50 50 L 150 50 L 100 150 Z" fill="none" stroke="black" stroke-width="2"/>
</svg>"""
    
    with open(test_svg, 'w') as f:
        f.write(svg_content)
    
    print(f"\n1. Created test SVG: {test_svg}")
    print("   Content: Triangle with Z command (explicit close)")
    
    # Extract points from SVG
    print("\n2. Extracting points from SVG...")
    try:
        points, closure_info = extract_path_points(test_svg, sampling_rate=10, reverse=False)
    except Exception as e:
        print(f"❌ Failed to extract points: {e}")
        return False
    
    print(f"\n3. Extracted {len(points)} points")
    
    # Check if any points have is_closed marker
    points_with_is_closed = [p for p in points if p.get('is_closed', False)]
    points_with_pen_up = [p for p in points if p.get('pen_up', False)]
    
    print(f"\n4. Analysis:")
    print(f"   - Points with is_closed=True: {len(points_with_is_closed)}")
    print(f"   - Points with pen_up=True: {len(points_with_pen_up)}")
    
    if points_with_is_closed:
        print("\n5. Points with is_closed marker:")
        for i, p in enumerate(points_with_is_closed):
            print(f"   Point {i+1}: x={p['x']:.2f}, y={p['y']:.2f}, pen_up={p.get('pen_up', False)}, is_closed={p.get('is_closed', False)}")
    
    # Verify the fix
    success = True
    print("\n6. Verification:")
    
    if len(points_with_is_closed) == 0:
        print("   ❌ FAIL: No points have is_closed marker!")
        print("      The last segment's closing point should have is_closed=True")
        success = False
    else:
        print(f"   ✅ PASS: Found {len(points_with_is_closed)} point(s) with is_closed marker")
        
        # Verify that is_closed points also have pen_up
        for p in points_with_is_closed:
            if not p.get('pen_up', False):
                print(f"   ❌ FAIL: Point with is_closed=True missing pen_up marker: {p}")
                success = False
            else:
                print(f"   ✅ PASS: Point with is_closed=True also has pen_up=True")
    
    # Verify closure info
    if closure_info:
        print("\n7. Closure information:")
        for info in closure_info:
            print(f"   - Path {info['path_index']+1}, Subpath {info['subpath_index']+1}:")
            print(f"     * has_z_command: {info['has_z_command']}")
            print(f"     * is_truly_closed: {info['is_truly_closed']}")
            print(f"     * closure_method: {info['closure_method']}")
    
    # Clean up
    if os.path.exists(test_svg):
        os.remove(test_svg)
    
    print("\n" + "=" * 80)
    if success:
        print("✅ TEST PASSED: is_closed markers are properly extracted")
    else:
        print("❌ TEST FAILED: is_closed markers are missing or incorrect")
    print("=" * 80)
    
    return success


def test_with_real_svg():
    """Test with the real SVG file from test-layer.json"""
    print("\n" + "=" * 80)
    print("TEST: is_closed extraction from real SVG (doodle/fin.svg)")
    print("=" * 80)
    
    svg_path = "doodle/fin.svg"
    if not os.path.exists(svg_path):
        print(f"⚠️  SVG file not found: {svg_path}")
        print("   Skipping this test")
        return None
    
    try:
        from path_extractor import extract_path_points
    except ImportError as e:
        print(f"❌ Failed to import path_extractor: {e}")
        return False
    
    print(f"\n1. Extracting points from {svg_path}...")
    try:
        points, closure_info = extract_path_points(svg_path, sampling_rate=8, reverse=False)
    except Exception as e:
        print(f"❌ Failed to extract points: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print(f"\n2. Extracted {len(points)} points")
    
    # Check if any points have is_closed marker
    points_with_is_closed = [p for p in points if p.get('is_closed', False)]
    
    print(f"\n3. Found {len(points_with_is_closed)} points with is_closed=True")
    
    if points_with_is_closed:
        print("\n4. Sample of points with is_closed marker:")
        for i, p in enumerate(points_with_is_closed[:5]):
            print(f"   Point {i+1}: x={p['x']:.2f}, y={p['y']:.2f}, pen_up={p.get('pen_up', False)}")
        if len(points_with_is_closed) > 5:
            print(f"   ... and {len(points_with_is_closed) - 5} more")
    
    success = len(points_with_is_closed) > 0
    
    print("\n" + "=" * 80)
    if success:
        print(f"✅ TEST PASSED: Found {len(points_with_is_closed)} closed path markers in real SVG")
    else:
        print("❌ TEST FAILED: No closed path markers found in real SVG")
    print("=" * 80)
    
    return success


if __name__ == "__main__":
    print("\nTesting is_closed marker extraction fix")
    print("=========================================\n")
    
    # Run basic test
    test1_passed = test_is_closed_extraction()
    
    # Run test with real SVG
    test2_passed = test_with_real_svg()
    
    print("\n\nFINAL RESULTS")
    print("=============")
    print(f"Basic test: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    if test2_passed is not None:
        print(f"Real SVG test: {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    else:
        print("Real SVG test: ⚠️  SKIPPED")
    
    # Exit with appropriate code
    if test1_passed and (test2_passed is None or test2_passed):
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)
