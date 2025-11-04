#!/usr/bin/env python3
"""
Test that SVG color extraction correctly inherits colors from parent elements
"""
import sys
import os

# Add docs directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

from path_extractor import extract_svg_colors

def test_color_inheritance():
    """Test that colors are inherited from parent SVG/g elements"""
    print("Testing SVG color inheritance...")
    
    # Test fl.svg which has fill="#000000" on root <svg> element
    fl_path = os.path.join(os.path.dirname(__file__), 'doodle', 'fl.svg')
    colors = extract_svg_colors(fl_path)
    
    print(f"  fl.svg colors: {colors}")
    
    assert colors is not None, "Should extract colors from fl.svg"
    assert colors['fill'] == '#000000', f"Should extract fill=#000000, got {colors['fill']}"
    
    print("  ✓ Correctly extracted fill color from root SVG element")
    
    # Test aa.svg which also has fill on root element
    aa_path = os.path.join(os.path.dirname(__file__), 'doodle', 'aa.svg')
    aa_colors = extract_svg_colors(aa_path)
    
    print(f"  aa.svg colors: {aa_colors}")
    
    assert aa_colors is not None, "Should extract colors from aa.svg"
    assert aa_colors['fill'] == '#000000', f"Should extract fill=#000000 from aa.svg, got {aa_colors['fill']}"
    
    print("  ✓ Correctly extracted fill color from aa.svg")
    
    print("\n✅ SVG color inheritance test passed!")
    return True

if __name__ == "__main__":
    try:
        success = test_color_inheritance()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
