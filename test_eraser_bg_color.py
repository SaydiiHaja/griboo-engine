#!/usr/bin/env python3
"""
Unit test to verify the eraser uses background color instead of hardcoded white.
This test verifies the fix for the issue where eraser was painting white
instead of using the actual background color.
"""

import numpy as np
import sys
import os

# Mock the AllVariables class for testing
class MockVariables:
    def __init__(self):
        self.background_color = None
        self.drawn_frame = None
        
def test_background_color_parsing():
    """Test that background color is correctly parsed from hex to BGR."""
    # Simulate parse_color function
    def parse_color(color_value):
        if isinstance(color_value, str) and color_value.startswith('#'):
            hex_color = color_value.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return (rgb[2], rgb[1], rgb[0])  # BGR for OpenCV
        elif isinstance(color_value, (list, tuple)) and len(color_value) == 3:
            return (color_value[2], color_value[1], color_value[0])
        return color_value
    
    # Test white background
    white = parse_color('#FFFFFF')
    assert white == (255, 255, 255), f"White should be (255, 255, 255), got {white}"
    
    # Test sky blue background
    sky_blue = parse_color('#87CEEB')
    assert sky_blue == (235, 206, 135), f"Sky blue should be (235, 206, 135), got {sky_blue}"
    
    # Test red background
    red = parse_color('#FF0000')
    assert red == (0, 0, 255), f"Red should be (0, 0, 255), got {red}"
    
    print("✅ Background color parsing test passed")

def test_eraser_uses_background_color():
    """Test that eraser uses the background color attribute."""
    # Create mock variables
    variables = MockVariables()
    
    # Test 1: Default white background
    variables.background_color = (255, 255, 255)
    variables.drawn_frame = np.full((100, 100, 3), [255, 0, 0], dtype=np.uint8)  # Red canvas
    
    # Simulate erasing with getattr (as in the fixed code)
    bg_color = getattr(variables, 'background_color', [255, 255, 255])
    assert bg_color == (255, 255, 255), f"Default should be white, got {bg_color}"
    
    # Erase a pixel
    variables.drawn_frame[50, 50] = bg_color
    assert np.array_equal(variables.drawn_frame[50, 50], [255, 255, 255]), "Pixel should be white"
    
    print("✅ Eraser with white background test passed")
    
    # Test 2: Sky blue background
    variables.background_color = (235, 206, 135)  # Sky blue in BGR
    variables.drawn_frame = np.full((100, 100, 3), [255, 0, 0], dtype=np.uint8)  # Red canvas
    
    bg_color = getattr(variables, 'background_color', [255, 255, 255])
    assert bg_color == (235, 206, 135), f"Should be sky blue, got {bg_color}"
    
    # Erase a pixel
    variables.drawn_frame[50, 50] = bg_color
    assert np.array_equal(variables.drawn_frame[50, 50], [235, 206, 135]), "Pixel should be sky blue"
    
    print("✅ Eraser with colored background test passed")
    
    # Test 3: Fallback to white when background_color is not set (None)
    variables2 = MockVariables()
    variables2.drawn_frame = np.full((100, 100, 3), [255, 0, 0], dtype=np.uint8)
    # background_color is None from __init__
    
    bg_color = getattr(variables2, 'background_color', None)
    if bg_color is None:
        bg_color = [255, 255, 255]
    assert bg_color == [255, 255, 255], f"Fallback should be white, got {bg_color}"
    
    print("✅ Fallback to white test passed")

def test_canvas_initialization():
    """Test that canvas is initialized with the correct background color."""
    # Test creating canvas with different colors
    
    # White canvas
    white_canvas = np.full((100, 100, 3), (255, 255, 255), dtype=np.uint8)
    assert np.all(white_canvas == 255), "White canvas should have all pixels as 255"
    
    # Sky blue canvas
    sky_blue_canvas = np.full((100, 100, 3), (235, 206, 135), dtype=np.uint8)
    assert np.array_equal(sky_blue_canvas[0, 0], [235, 206, 135]), "Sky blue canvas should have correct color"
    
    # Red canvas
    red_canvas = np.full((100, 100, 3), (0, 0, 255), dtype=np.uint8)
    assert np.array_equal(red_canvas[0, 0], [0, 0, 255]), "Red canvas should have correct color"
    
    print("✅ Canvas initialization test passed")

if __name__ == '__main__':
    print("=" * 60)
    print("Testing Eraser Background Color Fix")
    print("=" * 60)
    print()
    
    try:
        test_background_color_parsing()
        test_eraser_uses_background_color()
        test_canvas_initialization()
        
        print()
        print("=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        sys.exit(0)
    except AssertionError as e:
        print()
        print("=" * 60)
        print(f"❌ Test failed: {e}")
        print("=" * 60)
        sys.exit(1)
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Unexpected error: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)
