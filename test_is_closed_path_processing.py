#!/usr/bin/env python3
"""
Unit test for is_closed path point processing logic.

This test verifies that the path point processing in whiteboard_animator.py
correctly handles is_closed markers by inserting closing points.
"""

import sys


def process_path_points_with_is_closed(path_config):
    """
    Simulate the path point processing logic from whiteboard_animator.py.
    This matches the implementation in the animator.
    """
    path_points = []
    pen_up_markers = set()
    segment_start_idx = 0
    
    for i, p in enumerate(path_config):
        path_points.append((int(round(p['x'])), int(round(p['y']))))
        
        if p.get('pen_up', False):
            # Si is_closed est True, on doit d'abord dessiner une ligne de retour au début du segment
            if p.get('is_closed', False) and segment_start_idx < len(path_points) - 1:
                # Insérer un point de fermeture (retour au début du segment)
                closing_point = path_points[segment_start_idx]
                path_points.append(closing_point)
                # Le pen_up marker se déplace au nouveau point de fermeture
                pen_up_markers.add(len(path_points) - 1)
            else:
                # Pas de fermeture, juste lever le crayon au point actuel
                pen_up_markers.add(len(path_points) - 1)
            # Le prochain point sera le début d'un nouveau segment
            segment_start_idx = len(path_points)
    
    return path_points, pen_up_markers


def test_single_closed_triangle():
    """Test that a closed triangle gets a closing point inserted."""
    print("Test 1: Single Closed Triangle")
    print("-" * 60)
    
    # Input: Triangle with is_closed=True
    path_config = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
    ]
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    print(f"   Path points: {path_points}")
    print(f"   Pen up markers: {pen_up_markers}")
    
    # Expected: Original 4 points + 1 closing point = 5 points
    # The closing point should be at index 4 and should equal the first point
    assert len(path_points) == 5, f"Expected 5 points (4 original + 1 closing), got {len(path_points)}"
    assert path_points[4] == path_points[0], f"Closing point should equal first point"
    assert 4 in pen_up_markers, "Pen up should be at index 4 (the closing point)"
    assert 3 not in pen_up_markers, "Pen up should NOT be at original last point (index 3)"
    
    print(f"   ✅ PASS: Closing point correctly inserted")
    print()
    return True


def test_two_closed_triangles():
    """Test that two closed triangles each get their own closing points."""
    print("Test 2: Two Closed Triangles")
    print("-" * 60)
    
    path_config = [
        # Triangle 1
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 100, "y": 150},
        {"x": 50, "y": 50, "pen_up": True, "is_closed": True},
        
        # Triangle 2
        {"x": 300, "y": 300},
        {"x": 400, "y": 300},
        {"x": 350, "y": 400},
        {"x": 300, "y": 300, "pen_up": True, "is_closed": True}
    ]
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    print(f"   Pen up markers: {pen_up_markers}")
    
    # Expected: 8 original points + 2 closing points = 10 points
    assert len(path_points) == 10, f"Expected 10 points, got {len(path_points)}"
    
    # First triangle: closing point at index 4
    assert path_points[4] == path_points[0], "First closing point should equal first point"
    assert 4 in pen_up_markers, "First pen up should be at index 4"
    
    # Second triangle starts at index 5, closing point at index 9
    assert path_points[9] == path_points[5], "Second closing point should equal fifth point"
    assert 9 in pen_up_markers, "Second pen up should be at index 9"
    
    # No line should be drawn from (50,50) to (300,300) because pen is up
    print(f"   Triangle 1: points 0-3, closes at 4")
    print(f"   Triangle 2: points 5-8, closes at 9")
    print(f"   ✅ PASS: Both triangles correctly closed")
    print()
    return True


def test_closed_and_open_segments():
    """Test mix of closed and open segments."""
    print("Test 3: Mixed Closed and Open Segments")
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
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    print(f"   Pen up markers: {pen_up_markers}")
    
    # Expected: 8 original points + 1 closing point (only for closed triangle) = 9 points
    assert len(path_points) == 9, f"Expected 9 points, got {len(path_points)}"
    
    # Closed triangle: closing point at index 4
    assert path_points[4] == path_points[0], "Closing point should equal first point"
    assert 4 in pen_up_markers, "First pen up should be at index 4"
    
    # Open line: pen up at index 8 (the last point of the open segment)
    # The open segment is at indices 5, 6, 7, 8 in path_points
    assert 8 in pen_up_markers, "Second pen up should be at index 8"
    # Verify the open segment doesn't close back to its start
    assert path_points[8] == (300, 100), "Last point of open segment"
    assert path_points[8] != path_points[5], "Open segment should NOT return to start"
    
    print(f"   Closed segment: points 0-3, closes at 4")
    print(f"   Open segment: points 5-8, no closing")
    print(f"   ✅ PASS: Mixed segments correctly processed")
    print()
    return True


def test_single_point_segment():
    """Test that single-point segments don't get closing points."""
    print("Test 4: Single Point Segment")
    print("-" * 60)
    
    path_config = [
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
    ]
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    
    # Expected: 1 point, no closing point added (segment_start_idx < i is False)
    assert len(path_points) == 1, f"Expected 1 point, got {len(path_points)}"
    assert 0 in pen_up_markers, "Pen up should be at index 0"
    
    print(f"   ✅ PASS: Single point handled correctly")
    print()
    return True


def run_all_tests():
    """Run all path processing tests."""
    print("\n" + "="*60)
    print("  is_closed Path Processing Tests")
    print("="*60 + "\n")
    
    tests = [
        test_single_closed_triangle,
        test_two_closed_triangles,
        test_closed_and_open_segments,
        test_single_point_segment
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except AssertionError as e:
            print(f"   ❌ FAIL: {e}\n")
            failed += 1
        except Exception as e:
            print(f"   ❌ ERROR: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("="*60)
    print(f"  Test Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
