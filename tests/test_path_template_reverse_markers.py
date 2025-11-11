#!/usr/bin/env python3
"""
Test for pen_up and is_closed markers preservation when using path_template with reverse=True.

This test verifies that when path_template.get_path_config() is called with reverse=True,
the pen_up and is_closed markers remain on the correct points (segment endpoints) after reversal.

Issue: When reversing points using simple list reversal [::-1], the metadata markers
(pen_up, is_closed) were moved to the wrong positions, breaking the rendering logic.

Expected behavior:
- Each segment should have pen_up/is_closed markers on its LAST point
- After reversing, markers should still be on segment endpoints (now the new last points)
- Multiple segments should each maintain their markers correctly
"""

import sys
import os

# Add the whiteboard directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from path_template import PathConfigTemplate


def test_single_closed_triangle_reversed():
    """Test that a single closed triangle maintains markers after reversal."""
    print("Test 1: Single Closed Triangle with reverse=True")
    print("-" * 60)
    
    # Create a simple closed triangle
    path_config = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
    ]
    
    template = PathConfigTemplate(path_config, 640, 640)
    reversed_points = template.get_path_config(640, 640, reverse=True)
    
    print(f"   Original: {len(path_config)} points")
    print(f"   Reversed: {len(reversed_points)} points")
    
    # Check that pen_up and is_closed are on the LAST point
    last_point = reversed_points[-1]
    first_point = reversed_points[0]
    
    # First point should NOT have the markers
    if first_point.get('pen_up') or first_point.get('is_closed'):
        print(f"   ❌ FAIL: Markers incorrectly on first point")
        return False
    
    # Last point should have both markers
    if not (last_point.get('pen_up') and last_point.get('is_closed')):
        print(f"   ❌ FAIL: Markers missing on last point")
        return False
    
    print(f"   ✅ PASS: Markers correctly on last point")
    return True


def test_two_closed_triangles_reversed():
    """Test that two closed triangles maintain markers after reversal."""
    print("\nTest 2: Two Closed Triangles with reverse=True")
    print("-" * 60)
    
    # Two separate closed triangles
    path_config = [
        # Triangle 1
        {"x": 50, "y": 50, "path_id": 0},
        {"x": 150, "y": 50, "path_id": 0},
        {"x": 100, "y": 150, "path_id": 0},
        {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
        
        # Triangle 2
        {"x": 300, "y": 300, "path_id": 1},
        {"x": 400, "y": 300, "path_id": 1},
        {"x": 350, "y": 400, "path_id": 1},
        {"x": 300, "y": 300, "pen_up": True, "path_id": 1, "is_closed": True}
    ]
    
    template = PathConfigTemplate(path_config, 640, 640)
    reversed_points = template.get_path_config(640, 640, reverse=True)
    
    # Find segment boundaries
    segments = []
    segment_start = 0
    for i, p in enumerate(reversed_points):
        if p.get('pen_up'):
            segments.append((segment_start, i))
            segment_start = i + 1
    
    print(f"   Found {len(segments)} segments")
    
    if len(segments) != 2:
        print(f"   ❌ FAIL: Expected 2 segments, found {len(segments)}")
        return False
    
    # Check each segment
    all_correct = True
    for seg_idx, (start, end) in enumerate(segments):
        segment_points = reversed_points[start:end+1]
        last_point = segment_points[-1]
        
        # Check that first point doesn't have markers
        if segment_points[0].get('pen_up') or segment_points[0].get('is_closed'):
            print(f"   ❌ FAIL: Segment {seg_idx} has markers on first point")
            all_correct = False
        
        # Check that last point has both markers
        if not (last_point.get('pen_up') and last_point.get('is_closed')):
            print(f"   ❌ FAIL: Segment {seg_idx} missing markers on last point")
            all_correct = False
    
    if all_correct:
        print(f"   ✅ PASS: All segments have correct marker placement")
    
    return all_correct


def test_mixed_closed_and_open_reversed():
    """Test reversing with mixed closed and open segments."""
    print("\nTest 3: Mixed Closed and Open Segments with reverse=True")
    print("-" * 60)
    
    path_config = [
        # Closed triangle
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 100, "y": 150},
        {"x": 50, "y": 50, "pen_up": True, "is_closed": True},
        
        # Open line (no is_closed)
        {"x": 200, "y": 50},
        {"x": 300, "y": 100},
        {"x": 200, "y": 100},
        {"x": 300, "y": 100, "pen_up": True}  # No is_closed
    ]
    
    template = PathConfigTemplate(path_config, 640, 640)
    reversed_points = template.get_path_config(640, 640, reverse=True)
    
    # Find segments
    segments = []
    segment_start = 0
    for i, p in enumerate(reversed_points):
        if p.get('pen_up'):
            segments.append((segment_start, i, p.get('is_closed', False)))
            segment_start = i + 1
    
    print(f"   Found {len(segments)} segments")
    
    if len(segments) != 2:
        print(f"   ❌ FAIL: Expected 2 segments, found {len(segments)}")
        return False
    
    all_correct = True
    
    # First segment should be closed
    seg0_start, seg0_end, seg0_closed = segments[0]
    seg0_points = reversed_points[seg0_start:seg0_end+1]
    seg0_last = seg0_points[-1]
    
    if not seg0_last.get('pen_up'):
        print(f"   ❌ FAIL: Closed segment missing pen_up on last point")
        all_correct = False
    if not seg0_last.get('is_closed'):
        print(f"   ❌ FAIL: Closed segment missing is_closed on last point")
        all_correct = False
    
    # Second segment should be open
    seg1_start, seg1_end, seg1_closed = segments[1]
    seg1_points = reversed_points[seg1_start:seg1_end+1]
    seg1_last = seg1_points[-1]
    
    if not seg1_last.get('pen_up'):
        print(f"   ❌ FAIL: Open segment missing pen_up on last point")
        all_correct = False
    if seg1_last.get('is_closed'):
        print(f"   ❌ FAIL: Open segment should not have is_closed")
        all_correct = False
    
    if all_correct:
        print(f"   ✅ PASS: Mixed segments correctly handled")
    
    return all_correct


def test_reverse_with_position():
    """Test that reverse + position combination works correctly."""
    print("\nTest 4: Reverse with Position")
    print("-" * 60)
    
    path_config = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
    ]
    
    template = PathConfigTemplate(path_config, 640, 640)
    
    # Get reversed points with position
    reversed_points = template.get_path_config(
        640, 640, 
        reverse=True, 
        position=(200, 100)
    )
    
    # Check that markers are preserved
    last_point = reversed_points[-1]
    
    if not (last_point.get('pen_up') and last_point.get('is_closed')):
        print(f"   ❌ FAIL: Markers not preserved with position")
        return False
    
    # Check that position was applied (first point should be near 200, 100)
    first_x = reversed_points[0]['x']
    first_y = reversed_points[0]['y']
    
    # Should be positioned around (200, 100)
    if abs(first_x - 200) > 10 or abs(first_y - 100) > 10:
        print(f"   ❌ FAIL: Position not correctly applied: ({first_x}, {first_y})")
        return False
    
    print(f"   ✅ PASS: Reverse + position works correctly")
    return True


def test_reverse_with_scale_factor():
    """Test that reverse + scale_factor combination works correctly."""
    print("\nTest 5: Reverse with Scale Factor")
    print("-" * 60)
    
    path_config = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
    ]
    
    template = PathConfigTemplate(path_config, 640, 640)
    
    # Get reversed points with scale_factor
    reversed_points = template.get_path_config(
        640, 640, 
        reverse=True, 
        scale_factor=0.5
    )
    
    # Check that markers are preserved
    last_point = reversed_points[-1]
    
    if not (last_point.get('pen_up') and last_point.get('is_closed')):
        print(f"   ❌ FAIL: Markers not preserved with scale_factor")
        return False
    
    print(f"   ✅ PASS: Reverse + scale_factor works correctly")
    return True


def run_all_tests():
    """Run all path_template reverse marker tests."""
    print("\n" + "="*60)
    print("  Path Template Reverse Marker Tests")
    print("="*60 + "\n")
    
    tests = [
        test_single_closed_triangle_reversed,
        test_two_closed_triangles_reversed,
        test_mixed_closed_and_open_reversed,
        test_reverse_with_position,
        test_reverse_with_scale_factor
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*60)
    print(f"  Test Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
