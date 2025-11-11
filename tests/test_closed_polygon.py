#!/usr/bin/env python3
"""
Test for Closed Polygon Detection

This test verifies that the system correctly detects and closes polygons
where the start and end points meet.
"""

import sys
import os

# Import the connectivity analyzer
from polygon_connectivity import (
    analyze_polygon_connectivity,
    is_polygon_closed,
    close_polygon,
    print_connectivity_report
)


def test_closed_polygon_square():
    """Test detection of a closed square polygon."""
    print("Test 1: Closed Square Polygon")
    print("-" * 60)
    
    # Square with start and end points meeting
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50},
        {"x": 10, "y": 10}  # Closing point
    ]
    
    analysis = analyze_polygon_connectivity(points)
    closed = is_polygon_closed(points)
    
    assert analysis['is_connected'] == True, "Should be connected"
    assert analysis['is_closed'] == True, "Should be closed"
    assert closed == True, "is_polygon_closed should return True"
    assert analysis['total_points'] == 5, "Should have 5 points"
    
    print("✅ Closed square polygon test passed")
    print(f"   Analysis: {analysis['description']}")
    print(f"   Closed: {closed}\n")
    return True


def test_open_polygon_square():
    """Test detection of an open square polygon."""
    print("Test 2: Open Square Polygon")
    print("-" * 60)
    
    # Square without closing point
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50}
    ]
    
    analysis = analyze_polygon_connectivity(points)
    closed = is_polygon_closed(points)
    
    assert analysis['is_connected'] == True, "Should be connected"
    assert analysis['is_closed'] == False, "Should not be closed"
    assert closed == False, "is_polygon_closed should return False"
    assert analysis['total_points'] == 4, "Should have 4 points"
    
    print("✅ Open square polygon test passed")
    print(f"   Analysis: {analysis['description']}")
    print(f"   Closed: {closed}\n")
    return True


def test_close_polygon_function():
    """Test the close_polygon function."""
    print("Test 3: Close Polygon Function")
    print("-" * 60)
    
    # Open square
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50}
    ]
    
    # Close the polygon
    closed_points = close_polygon(points)
    
    assert len(closed_points) == 5, "Should have 5 points after closing"
    assert closed_points[-1]['x'] == 10, "Last point x should be 10"
    assert closed_points[-1]['y'] == 10, "Last point y should be 10"
    assert is_polygon_closed(closed_points) == True, "Closed polygon should be detected as closed"
    
    # Verify the analysis of closed polygon
    analysis = analyze_polygon_connectivity(closed_points)
    assert analysis['is_closed'] == True, "Analysis should show closed"
    
    print("✅ Close polygon function test passed")
    print(f"   Original points: {len(points)}")
    print(f"   Closed points: {len(closed_points)}")
    print(f"   Last point: ({closed_points[-1]['x']}, {closed_points[-1]['y']})\n")
    return True


def test_already_closed_polygon():
    """Test that close_polygon doesn't add extra point to already closed polygon."""
    print("Test 4: Already Closed Polygon")
    print("-" * 60)
    
    # Already closed square
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50},
        {"x": 10, "y": 10}
    ]
    
    # Try to close - should not add extra point
    closed_points = close_polygon(points)
    
    assert len(closed_points) == 5, "Should still have 5 points"
    assert closed_points == points, "Points should be unchanged"
    
    print("✅ Already closed polygon test passed")
    print(f"   Points unchanged: {len(closed_points)} == {len(points)}\n")
    return True


def test_close_polygon_with_path_id():
    """Test that close_polygon preserves path_id metadata."""
    print("Test 5: Close Polygon with path_id Preservation")
    print("-" * 60)
    
    # Open triangle with path_id
    points = [
        {"x": 10, "y": 10, "path_id": 0},
        {"x": 50, "y": 10, "path_id": 0},
        {"x": 30, "y": 50, "path_id": 0}
    ]
    
    closed_points = close_polygon(points)
    
    assert len(closed_points) == 4, "Should have 4 points after closing"
    assert 'path_id' in closed_points[-1], "Closing point should have path_id"
    assert closed_points[-1]['path_id'] == 0, "path_id should be preserved"
    
    print("✅ Close polygon with path_id test passed")
    print(f"   path_id preserved: {closed_points[-1].get('path_id')}\n")
    return True


def test_nearly_closed_polygon():
    """Test polygon that is nearly closed (within tolerance)."""
    print("Test 6: Nearly Closed Polygon")
    print("-" * 60)
    
    # Square with tiny gap (0.005 distance)
    points = [
        {"x": 10.0, "y": 10.0},
        {"x": 50.0, "y": 10.0},
        {"x": 50.0, "y": 50.0},
        {"x": 10.0, "y": 50.0},
        {"x": 10.003, "y": 10.004}  # Very close to start, within default tolerance
    ]
    
    closed = is_polygon_closed(points, tolerance=0.01)
    analysis = analyze_polygon_connectivity(points)
    
    assert closed == True, "Should be considered closed with tolerance"
    assert analysis['is_closed'] == True, "Analysis should show closed"
    
    print("✅ Nearly closed polygon test passed")
    print(f"   Detected as closed with tolerance: {closed}\n")
    return True


def test_array_format():
    """Test closed polygon detection with 2D array format."""
    print("Test 7: Array Format Closed Polygon")
    print("-" * 60)
    
    # Closed triangle in array format
    closed_points = [[10, 10], [50, 10], [30, 50], [10, 10]]
    open_points = [[10, 10], [50, 10], [30, 50]]
    
    closed_result = is_polygon_closed(closed_points)
    open_result = is_polygon_closed(open_points)
    
    assert closed_result == True, "Closed triangle should be detected"
    assert open_result == False, "Open triangle should be detected"
    
    print("✅ Array format test passed")
    print(f"   Closed triangle: {closed_result}")
    print(f"   Open triangle: {open_result}\n")
    return True


def test_print_report_closed():
    """Test print connectivity report with closed polygon."""
    print("Test 8: Print Report for Closed Polygon")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50},
        {"x": 10, "y": 10}
    ]
    
    analysis = print_connectivity_report(points, "Closed Square")
    
    assert analysis['is_closed'] == True, "Should be closed"
    
    print("✅ Print report test passed\n")
    return True


def test_print_report_open():
    """Test print connectivity report with open polygon."""
    print("Test 9: Print Report for Open Polygon")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50}
    ]
    
    analysis = print_connectivity_report(points, "Open Square")
    
    assert analysis['is_closed'] == False, "Should not be closed"
    
    print("✅ Print report test passed\n")
    return True


def run_all_tests():
    """Run all closed polygon tests."""
    print("\n" + "="*60)
    print("  Closed Polygon Detection Tests")
    print("="*60 + "\n")
    
    tests = [
        test_closed_polygon_square,
        test_open_polygon_square,
        test_close_polygon_function,
        test_already_closed_polygon,
        test_close_polygon_with_path_id,
        test_nearly_closed_polygon,
        test_array_format,
        test_print_report_closed,
        test_print_report_open
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"❌ Test failed: {e}\n")
            failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}\n")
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
