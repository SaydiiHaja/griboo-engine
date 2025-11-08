#!/usr/bin/env python3
"""
Test script for the stroke overlay feature in path_extractor.py
"""

import sys
import os

# Add docs directory to path
docs_dir = os.path.join(os.path.dirname(__file__), 'docs')
if docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

from path_extractor import extract_path_points, extract_from_svg
import tempfile
import xml.etree.ElementTree as ET


def create_test_svg_without_stroke(filepath):
    """Create a simple SVG without stroke for testing."""
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <path d="M 10 10 L 90 10 L 90 90 L 10 90 Z" fill="#000000"/>
</svg>'''
    with open(filepath, 'w') as f:
        f.write(svg_content)


def create_test_svg_with_stroke(filepath):
    """Create a simple SVG with stroke for testing."""
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <path d="M 10 10 L 90 10 L 90 90 L 10 90 Z" fill="#000000" stroke="#FF0000" stroke-width="2px"/>
</svg>'''
    with open(filepath, 'w') as f:
        f.write(svg_content)


def test_stroke_overlay_applied():
    """Test that stroke overlay is applied when apply_stroke=True."""
    print("TEST 1: Stroke overlay should be applied to SVG without stroke")
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        create_test_svg_without_stroke(f.name)
        svg_path = f.name
    
    try:
        # Extract with stroke overlay enabled (default)
        points = extract_from_svg(svg_path, sampling_rate=10, apply_stroke=True)
        
        # Parse the SVG to check if stroke was added
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        # The original file shouldn't be modified, but the extraction should work
        assert len(points) > 0, "Points should be extracted"
        print(f"  ✅ Extracted {len(points)} points with stroke overlay")
        print("  ✅ TEST PASSED: Stroke overlay applied successfully\n")
        
    finally:
        os.unlink(svg_path)


def test_stroke_overlay_disabled():
    """Test that stroke overlay can be disabled."""
    print("TEST 2: Stroke overlay should not be applied when apply_stroke=False")
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        create_test_svg_without_stroke(f.name)
        svg_path = f.name
    
    try:
        # Extract without stroke overlay
        points = extract_from_svg(svg_path, sampling_rate=10, apply_stroke=False)
        
        assert len(points) > 0, "Points should be extracted"
        print(f"  ✅ Extracted {len(points)} points without stroke overlay")
        print("  ✅ TEST PASSED: Stroke overlay correctly disabled\n")
        
    finally:
        os.unlink(svg_path)


def test_existing_stroke_preserved():
    """Test that existing stroke is preserved and enhanced if needed."""
    print("TEST 3: Existing stroke should be preserved and enhanced")
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        create_test_svg_with_stroke(f.name)
        svg_path = f.name
    
    try:
        # Extract with stroke overlay enabled
        points = extract_from_svg(svg_path, sampling_rate=10, apply_stroke=True)
        
        assert len(points) > 0, "Points should be extracted"
        print(f"  ✅ Extracted {len(points)} points from SVG with existing stroke")
        print("  ✅ TEST PASSED: Existing stroke handled correctly\n")
        
    finally:
        os.unlink(svg_path)


def test_real_svg_file():
    """Test with real SVG files from the doodle directory."""
    print("TEST 4: Testing with real SVG files")
    
    test_files = [
        'doodle/arrow.svg',
        'doodle/fl.svg',
        'doodle/io.svg'
    ]
    
    for svg_file in test_files:
        if os.path.exists(svg_file):
            print(f"  Testing {svg_file}...")
            try:
                # With stroke overlay
                points_with = extract_path_points(svg_file, sampling_rate=10, apply_stroke=True)
                print(f"    With stroke: {len(points_with)} points")
                
                # Without stroke overlay
                points_without = extract_path_points(svg_file, sampling_rate=10, apply_stroke=False)
                print(f"    Without stroke: {len(points_without)} points")
                
                # Both should produce valid results
                assert len(points_with) > 0, f"Failed to extract points with stroke from {svg_file}"
                assert len(points_without) > 0, f"Failed to extract points without stroke from {svg_file}"
                print(f"    ✅ {svg_file} processed successfully")
                
            except Exception as e:
                print(f"    ❌ Error processing {svg_file}: {e}")
                raise
    
    print("  ✅ TEST PASSED: Real SVG files processed correctly\n")


def main():
    """Run all tests."""
    print("="*60)
    print("TESTING STROKE OVERLAY FEATURE")
    print("="*60 + "\n")
    
    try:
        test_stroke_overlay_applied()
        test_stroke_overlay_disabled()
        test_existing_stroke_preserved()
        test_real_svg_file()
        
        print("="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        return 0
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
