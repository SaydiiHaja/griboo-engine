#!/usr/bin/env python3
"""Test that fl.svg extraction detects pen_up markers for disconnected paths"""

import sys
import os

# Add docs directory to path to import path_extractor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

from path_extractor import extract_path_points

def test_fl_svg_pen_up():
    """Test that fl.svg extraction detects pen_up markers"""
    print("Testing fl.svg extraction with pen_up detection...")
    
    svg_path = os.path.join(os.path.dirname(__file__), 'doodle', 'fl.svg')
    
    if not os.path.exists(svg_path):
        print(f"⚠️  Test SVG file not found: {svg_path}")
        return False
    
    print(f"  Using test file: {svg_path}")
    
    try:
        # Extract points from SVG
        points = extract_path_points(svg_path, sampling_rate=10, reverse=False)
        
        # Count pen_up markers
        pen_up_count = sum(1 for p in points if p.get('pen_up', False))
        
        print(f"  ✓ Extracted {len(points)} points from SVG")
        print(f"  ✓ Found {pen_up_count} pen_up markers")
        
        # Verify we have pen_up markers (fl.svg has multiple disconnected paths)
        assert pen_up_count > 0, "Should have pen_up markers for disconnected paths"
        
        # Show some pen_up markers
        pen_up_indices = [i for i, p in enumerate(points) if p.get('pen_up', False)]
        print(f"  ✓ Pen_up marker indices: {pen_up_indices[:5]}...")
        
        # Verify points have correct format
        assert 'x' in points[0], "Points should have 'x' coordinate"
        assert 'y' in points[0], "Points should have 'y' coordinate"
        
        print("\n✅ fl.svg pen_up detection test passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ fl.svg pen_up detection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_fl_svg_pen_up()
    sys.exit(0 if success else 1)
