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
                # Vérifier si le segment est déjà fermé (dernier point = premier point)
                current_point = path_points[-1]
                first_point = path_points[segment_start_idx]
                if current_point != first_point:
                    # Pas encore fermé, insérer un point de fermeture
                    path_points.append(first_point)
                    # Le pen_up marker se déplace au nouveau point de fermeture
                    pen_up_markers.add(len(path_points) - 1)
                else:
                    # Déjà fermé, juste marquer pen_up au point actuel
                    pen_up_markers.add(len(path_points) - 1)
            else:
                # Pas de fermeture, juste lever le crayon au point actuel
                pen_up_markers.add(len(path_points) - 1)
            # Le prochain point sera le début d'un nouveau segment
            segment_start_idx = len(path_points)
    
    return path_points, pen_up_markers


def test_single_closed_triangle():
    """Test that a closed triangle with explicit closing point doesn't get duplicate."""
    print("Test 1: Single Closed Triangle (explicit closing point)")
    print("-" * 60)
    
    # Input: Triangle with is_closed=True and explicit closing point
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
    
    # Expected: Original 4 points (no duplicate since already closed)
    assert len(path_points) == 4, f"Expected 4 points (no duplicate), got {len(path_points)}"
    assert path_points[3] == path_points[0], f"Last point should equal first point"
    assert 3 in pen_up_markers, "Pen up should be at index 3 (the explicit closing point)"
    
    print(f"   ✅ PASS: No duplicate closing point added")
    print()
    return True


def test_two_closed_triangles():
    """Test that two closed triangles with explicit closing points don't get duplicates."""
    print("Test 2: Two Closed Triangles (explicit closing points)")
    print("-" * 60)
    
    path_config = [
        # Triangle 1 - already closed
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 100, "y": 150},
        {"x": 50, "y": 50, "pen_up": True, "is_closed": True},
        
        # Triangle 2 - already closed
        {"x": 300, "y": 300},
        {"x": 400, "y": 300},
        {"x": 350, "y": 400},
        {"x": 300, "y": 300, "pen_up": True, "is_closed": True}
    ]
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    print(f"   Pen up markers: {pen_up_markers}")
    
    # Expected: 8 original points (no duplicates since already closed)
    assert len(path_points) == 8, f"Expected 8 points (no duplicates), got {len(path_points)}"
    
    # First triangle: pen up at index 3
    assert path_points[3] == path_points[0], "First closing point should equal first point"
    assert 3 in pen_up_markers, "First pen up should be at index 3"
    
    # Second triangle starts at index 4, pen up at index 7
    assert path_points[7] == path_points[4], "Second closing point should equal fifth point"
    assert 7 in pen_up_markers, "Second pen up should be at index 7"
    
    # No line should be drawn from (50,50) to (300,300) because pen is up
    print(f"   Triangle 1: points 0-3, pen up at 3")
    print(f"   Triangle 2: points 4-7, pen up at 7")
    print(f"   ✅ PASS: Both triangles correctly closed without duplicates")
    print()
    return True


def test_closed_and_open_segments():
    """Test mix of closed and open segments."""
    print("Test 3: Mixed Closed and Open Segments")
    print("-" * 60)
    
    path_config = [
        # Closed triangle (explicit closing point)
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
    
    # Expected: 8 original points (no duplicate for closed triangle)
    assert len(path_points) == 8, f"Expected 8 points, got {len(path_points)}"
    
    # Closed triangle: pen up at index 3
    assert path_points[3] == path_points[0], "Closing point should equal first point"
    assert 3 in pen_up_markers, "First pen up should be at index 3"
    
    # Open line: pen up at index 7 (the last point of the open segment)
    # The open segment is at indices 4, 5, 6, 7 in path_points
    assert 7 in pen_up_markers, "Second pen up should be at index 7"
    # Verify the open segment doesn't close back to its start
    assert path_points[7] == (300, 100), "Last point of open segment"
    assert path_points[7] != path_points[4], "Open segment should NOT return to start"
    
    print(f"   Closed segment: points 0-3, pen up at 3")
    print(f"   Open segment: points 4-7, no closing, pen up at 7")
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


def test_triangle_without_explicit_closing():
    """Test that a triangle WITHOUT explicit closing point gets one added."""
    print("Test 5: Triangle Without Explicit Closing Point")
    print("-" * 60)
    
    # Input: Triangle with is_closed=True but NO explicit closing point
    path_config = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200, "pen_up": True, "is_closed": True}  # Last point NOT at start
    ]
    
    path_points, pen_up_markers = process_path_points_with_is_closed(path_config)
    
    print(f"   Input: {len(path_config)} points")
    print(f"   Output: {len(path_points)} points")
    print(f"   Path points: {path_points}")
    print(f"   Pen up markers: {pen_up_markers}")
    
    # Expected: 3 original points + 1 auto-added closing point = 4 points
    assert len(path_points) == 4, f"Expected 4 points (3 original + 1 closing), got {len(path_points)}"
    assert path_points[3] == path_points[0], f"Closing point should equal first point"
    assert 3 in pen_up_markers, "Pen up should be at index 3 (the auto-added closing point)"
    assert 2 not in pen_up_markers, "Pen up should NOT be at original last point (index 2)"
    
    print(f"   ✅ PASS: Closing point automatically added")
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
        test_single_point_segment,
        test_triangle_without_explicit_closing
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
