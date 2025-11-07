#!/usr/bin/env python3
"""
Test for Polygon Connectivity Detection

This test verifies that the system correctly detects and reports on
connected vs isolated polygons with pen_up markers.
"""

import sys
import os

# Import the connectivity analyzer
from polygon_connectivity import (
    analyze_polygon_connectivity,
    get_segments,
    print_connectivity_report,
    add_connectivity_metadata
)


def test_connected_polygon():
    """Test analysis of a connected polygon (no pen_up markers)."""
    print("Test 1: Connected Polygon")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50}
    ]
    
    analysis = analyze_polygon_connectivity(points)
    
    assert analysis['is_connected'] == True, "Should be connected"
    assert analysis['segment_count'] == 1, "Should have 1 segment"
    assert analysis['pen_up_count'] == 0, "Should have 0 pen_up markers"
    assert analysis['type'] == 'connected', "Type should be 'connected'"
    assert analysis['total_points'] == 4, "Should have 4 points"
    
    print("✅ Connected polygon test passed")
    print(f"   Analysis: {analysis['description']}\n")
    return True


def test_isolated_polygon():
    """Test analysis of an isolated polygon (with pen_up markers)."""
    print("Test 2: Isolated Polygon")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10, "pen_up": True},
        {"x": 10, "y": 50},
        {"x": 50, "y": 50, "pen_up": True},
        {"x": 30, "y": 30},
        {"x": 40, "y": 40}
    ]
    
    analysis = analyze_polygon_connectivity(points)
    
    assert analysis['is_connected'] == False, "Should be isolated"
    assert analysis['segment_count'] == 3, "Should have 3 segments"
    assert analysis['pen_up_count'] == 2, "Should have 2 pen_up markers"
    assert analysis['type'] == 'isolated', "Type should be 'isolated'"
    assert analysis['total_points'] == 6, "Should have 6 points"
    assert len(analysis['pen_up_indices']) == 2, "Should have 2 pen_up indices"
    # Verify pen_up indices are at expected positions (1 and 3)
    assert 1 in analysis['pen_up_indices'], "Should have pen_up at index 1"
    assert 3 in analysis['pen_up_indices'], "Should have pen_up at index 3"
    
    print("✅ Isolated polygon test passed")
    print(f"   Analysis: {analysis['description']}\n")
    return True


def test_get_segments():
    """Test segment extraction from isolated polygon."""
    print("Test 3: Segment Extraction")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 20, "y": 20, "pen_up": True},
        {"x": 30, "y": 30},
        {"x": 40, "y": 40, "pen_up": True},
        {"x": 50, "y": 50},
        {"x": 60, "y": 60}
    ]
    
    segments = get_segments(points)
    
    assert len(segments) == 3, "Should have 3 segments"
    assert len(segments[0]) == 2, "Segment 1 should have 2 points"
    assert len(segments[1]) == 2, "Segment 2 should have 2 points"
    assert len(segments[2]) == 2, "Segment 3 should have 2 points"
    
    # Verify segment contents
    assert segments[0][0]['x'] == 10, "First point of segment 1"
    assert segments[0][1]['x'] == 20, "Second point of segment 1"
    assert segments[1][0]['x'] == 30, "First point of segment 2"
    assert segments[2][0]['x'] == 50, "First point of segment 3"
    
    print("✅ Segment extraction test passed")
    print(f"   Extracted {len(segments)} segments correctly\n")
    return True


def test_array_format():
    """Test with 2D array format (no pen_up support)."""
    print("Test 4: 2D Array Format")
    print("-" * 60)
    
    points = [[10, 10], [50, 10], [50, 50], [10, 50]]
    
    analysis = analyze_polygon_connectivity(points)
    
    assert analysis['is_connected'] == True, "Array format should be connected"
    assert analysis['segment_count'] == 1, "Should have 1 segment"
    assert analysis['pen_up_count'] == 0, "Should have 0 pen_up markers"
    assert analysis['type'] == 'connected', "Type should be 'connected'"
    
    print("✅ Array format test passed")
    print(f"   Analysis: {analysis['description']}\n")
    return True


def test_empty_polygon():
    """Test with empty points list."""
    print("Test 5: Empty Polygon")
    print("-" * 60)
    
    points = []
    
    analysis = analyze_polygon_connectivity(points)
    
    assert analysis['is_connected'] == False, "Empty should be not connected"
    assert analysis['segment_count'] == 0, "Should have 0 segments"
    assert analysis['total_points'] == 0, "Should have 0 points"
    assert analysis['type'] == 'empty', "Type should be 'empty'"
    
    print("✅ Empty polygon test passed")
    print(f"   Analysis: {analysis['description']}\n")
    return True


def test_single_segment():
    """Test polygon with single pen_up (2 segments)."""
    print("Test 6: Two-Segment Polygon")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10, "pen_up": True},
        {"x": 10, "y": 50},
        {"x": 50, "y": 50}
    ]
    
    analysis = analyze_polygon_connectivity(points)
    
    assert analysis['is_connected'] == False, "Should be isolated"
    assert analysis['segment_count'] == 2, "Should have 2 segments"
    assert analysis['pen_up_count'] == 1, "Should have 1 pen_up marker"
    assert "2 disconnected segments" in analysis['description'], "Description should mention 2 segments"
    
    print("✅ Two-segment polygon test passed")
    print(f"   Analysis: {analysis['description']}\n")
    return True


def test_metadata_addition():
    """Test adding connectivity metadata to shape config."""
    print("Test 7: Add Connectivity Metadata")
    print("-" * 60)
    
    shape_config = {
        "shape": "polygon",
        "points": [
            {"x": 10, "y": 10},
            {"x": 50, "y": 10, "pen_up": True},
            {"x": 30, "y": 30},
            {"x": 40, "y": 40}
        ],
        "color": "#000000"
    }
    
    updated_config = add_connectivity_metadata(shape_config)
    
    assert 'connectivity' in updated_config, "Should have connectivity metadata"
    assert updated_config['connectivity']['is_connected'] == False, "Should be isolated"
    assert updated_config['connectivity']['segment_count'] == 2, "Should have 2 segments"
    assert updated_config['connectivity']['type'] == 'isolated', "Type should be isolated"
    assert updated_config['connectivity']['pen_up_count'] == 1, "Should have 1 pen_up"
    
    print("✅ Metadata addition test passed")
    print(f"   Connectivity: {updated_config['connectivity']}\n")
    return True


def test_print_report():
    """Test the print connectivity report function."""
    print("Test 8: Print Connectivity Report")
    print("-" * 60)
    
    points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10, "pen_up": True},
        {"x": 10, "y": 50},
        {"x": 50, "y": 50, "pen_up": True},
        {"x": 30, "y": 30},
        {"x": 40, "y": 40}
    ]
    
    # This will print the report
    analysis = print_connectivity_report(points, "Test Shape")
    
    assert analysis is not None, "Should return analysis"
    assert analysis['segment_count'] == 3, "Should have 3 segments"
    
    print("✅ Report printing test passed\n")
    return True


def run_all_tests():
    """Run all connectivity tests."""
    print("\n" + "="*60)
    print("  Polygon Connectivity Detection Tests")
    print("="*60 + "\n")
    
    tests = [
        test_connected_polygon,
        test_isolated_polygon,
        test_get_segments,
        test_array_format,
        test_empty_polygon,
        test_single_segment,
        test_metadata_addition,
        test_print_report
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
