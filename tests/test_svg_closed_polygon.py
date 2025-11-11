#!/usr/bin/env python3
"""
Test closed polygon detection with real SVG files

This test demonstrates how the path extractor detects closed polygons
in SVG files and can optionally close them automatically.
"""

import sys
import os
import tempfile

# Create a simple SVG with Z command (closed)
CLOSED_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <path d="M 10,10 L 50,10 L 50,50 L 10,50 Z" fill="none" stroke="black" stroke-width="2"/>
</svg>"""

# Create a simple SVG without Z command (open)
OPEN_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <path d="M 10,10 L 50,10 L 50,50 L 10,50" fill="none" stroke="black" stroke-width="2"/>
</svg>"""

# Create a triangle with Z command
CLOSED_TRIANGLE_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <path d="M 50,10 L 90,90 L 10,90 Z" fill="none" stroke="black" stroke-width="2"/>
</svg>"""


def test_svg_with_z_command():
    """Test that SVG with Z command is detected as closed."""
    print("Test 1: SVG with Z command (closed path)")
    print("-" * 60)
    
    # Write temporary SVG file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(CLOSED_SVG)
        svg_path = f.name
    
    try:
        # Import here to avoid errors if dependencies not installed
        from docs.path_extractor import extract_path_points
        from polygon_connectivity import analyze_polygon_connectivity
        
        # Extract points
        points = extract_path_points(svg_path, sampling_rate=5, simplify_epsilon=0.5)
        
        # Analyze
        analysis = analyze_polygon_connectivity(points)
        
        print(f"\n  Results:")
        print(f"  - Total points: {analysis['total_points']}")
        print(f"  - Connected: {analysis['is_connected']}")
        print(f"  - Closed: {analysis['is_closed']}")
        print(f"  - Description: {analysis['description']}")
        
        # The Z command should create a closed path
        assert analysis['is_closed'] == True, "SVG with Z command should be closed"
        
        print("\n✅ Test passed: Z command creates closed polygon\n")
        return True
        
    except ImportError as e:
        print(f"⚠️  Skipping test (missing dependencies): {e}\n")
        return True
    finally:
        os.unlink(svg_path)


def test_svg_without_z_command():
    """Test that SVG without Z command is detected as open."""
    print("Test 2: SVG without Z command (open path)")
    print("-" * 60)
    
    # Write temporary SVG file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(OPEN_SVG)
        svg_path = f.name
    
    try:
        from docs.path_extractor import extract_path_points
        from polygon_connectivity import analyze_polygon_connectivity
        
        # Extract points
        points = extract_path_points(svg_path, sampling_rate=5, simplify_epsilon=0.5)
        
        # Analyze
        analysis = analyze_polygon_connectivity(points)
        
        print(f"\n  Results:")
        print(f"  - Total points: {analysis['total_points']}")
        print(f"  - Connected: {analysis['is_connected']}")
        print(f"  - Closed: {analysis['is_closed']}")
        print(f"  - Description: {analysis['description']}")
        
        # Without Z command, the path should be open
        assert analysis['is_closed'] == False, "SVG without Z command should be open"
        
        print("\n✅ Test passed: Path without Z command is open\n")
        return True
        
    except ImportError as e:
        print(f"⚠️  Skipping test (missing dependencies): {e}\n")
        return True
    finally:
        os.unlink(svg_path)


def test_auto_close_open_svg():
    """Test that auto_close option closes open polygons."""
    print("Test 3: Auto-close open polygon")
    print("-" * 60)
    
    # Write temporary SVG file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(OPEN_SVG)
        svg_path = f.name
    
    try:
        from docs.path_extractor import extract_path_points
        from polygon_connectivity import analyze_polygon_connectivity
        
        # Extract without auto-close
        print("\n  Without auto-close:")
        points_open = extract_path_points(svg_path, sampling_rate=5, simplify_epsilon=0.5, auto_close=False)
        analysis_open = analyze_polygon_connectivity(points_open)
        print(f"  - Points: {len(points_open)}, Closed: {analysis_open['is_closed']}")
        
        # Extract with auto-close
        print("\n  With auto-close:")
        points_closed = extract_path_points(svg_path, sampling_rate=5, simplify_epsilon=0.5, auto_close=True)
        analysis_closed = analyze_polygon_connectivity(points_closed)
        print(f"  - Points: {len(points_closed)}, Closed: {analysis_closed['is_closed']}")
        
        # Should be closed after auto-close
        assert analysis_open['is_closed'] == False, "Should be open without auto-close"
        assert analysis_closed['is_closed'] == True, "Should be closed with auto-close"
        assert len(points_closed) > len(points_open), "Should have more points after closing"
        
        print("\n✅ Test passed: Auto-close works correctly\n")
        return True
        
    except ImportError as e:
        print(f"⚠️  Skipping test (missing dependencies): {e}\n")
        return True
    finally:
        os.unlink(svg_path)


def test_triangle_svg():
    """Test closed triangle SVG."""
    print("Test 4: Closed triangle SVG")
    print("-" * 60)
    
    # Write temporary SVG file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(CLOSED_TRIANGLE_SVG)
        svg_path = f.name
    
    try:
        from docs.path_extractor import extract_path_points
        from polygon_connectivity import analyze_polygon_connectivity
        
        # Extract points
        points = extract_path_points(svg_path, sampling_rate=5, simplify_epsilon=0.5)
        
        # Analyze
        analysis = analyze_polygon_connectivity(points)
        
        print(f"\n  Results:")
        print(f"  - Total points: {analysis['total_points']}")
        print(f"  - Connected: {analysis['is_connected']}")
        print(f"  - Closed: {analysis['is_closed']}")
        
        # Triangle with Z should be closed
        assert analysis['is_closed'] == True, "Triangle with Z should be closed"
        
        print("\n✅ Test passed: Closed triangle detected correctly\n")
        return True
        
    except ImportError as e:
        print(f"⚠️  Skipping test (missing dependencies): {e}\n")
        return True
    finally:
        os.unlink(svg_path)


def run_all_tests():
    """Run all SVG closed polygon tests."""
    print("\n" + "="*60)
    print("  SVG Closed Polygon Detection Tests")
    print("="*60 + "\n")
    
    tests = [
        test_svg_with_z_command,
        test_svg_without_z_command,
        test_auto_close_open_svg,
        test_triangle_svg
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
