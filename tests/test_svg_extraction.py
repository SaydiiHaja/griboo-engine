#!/usr/bin/env python3
"""Test SVG extraction with local files"""

import sys
import os

# Add docs directory to path to import path_extractor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

from path_extractor import extract_path_points

def test_svg_extraction():
    """Test that SVG extraction works with local files"""
    print("Testing SVG extraction with local file...")
    
    # Use an existing SVG file
    svg_path = os.path.join(os.path.dirname(__file__), 'doodle', 'arrow.svg')
    
    if not os.path.exists(svg_path):
        print(f"⚠️  Test SVG file not found: {svg_path}")
        return False
    
    print(f"  Using test file: {svg_path}")
    
    try:
        # Extract points from SVG
        points = extract_path_points(svg_path, sampling_rate=10, reverse=False)
        
        # Verify we got points
        assert len(points) > 0, "Should extract points from SVG"
        assert 'x' in points[0], "Points should have 'x' coordinate"
        assert 'y' in points[0], "Points should have 'y' coordinate"
        
        print(f"  ✓ Extracted {len(points)} points from SVG")
        print(f"  ✓ First point: x={points[0]['x']}, y={points[0]['y']}")
        print(f"  ✓ Last point: x={points[-1]['x']}, y={points[-1]['y']}")
        
        print("\n✅ SVG extraction test passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ SVG extraction test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_svg_extraction()
    sys.exit(0 if success else 1)
