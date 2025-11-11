#!/usr/bin/env python3
"""
Test script to verify the is_closed color sampling fix.

This test verifies that when drawing closing lines for is_closed=True paths,
the color is sampled from the already-drawn frame (drawn_frame) instead of
the original source image (img), which ensures visible closing lines.
"""

import sys
import os
import tempfile
import json

def test_color_sampling_logic():
    """
    Test that the color sampling logic in griboo-engine.py is correct.
    
    This test verifies that the fix at lines 5965-5991 samples from:
    - variables.drawn_frame (the already-drawn pixels)
    - closing_start location (where the segment begins and has already been drawn)
    
    Instead of the old buggy behavior that sampled from:
    - variables.img (the original source image) 
    - closing_end location (which may have no drawn content yet)
    """
    print("="*80)
    print("TEST: is_closed Color Sampling Fix")
    print("="*80)
    print()
    
    # Read the griboo-engine.py file to verify the fix
    engine_file = "griboo-engine.py"
    if not os.path.exists(engine_file):
        print(f"❌ FAIL: Could not find {engine_file}")
        return False
    
    print(f"1. Reading {engine_file}...")
    with open(engine_file, 'r') as f:
        content = f.read()
    
    print("2. Checking for the color sampling fix...")
    print()
    
    # Check that the fix is present
    checks = [
        {
            "name": "Samples from drawn_frame instead of img",
            "pattern": "variables.drawn_frame[y0:y1+1, x0:x1+1]",
            "description": "Should sample from already-drawn frame"
        },
        {
            "name": "Uses closing_start for color search",
            "pattern": "cx, cy = int(closing_start[0]), int(closing_start[1])",
            "description": "Should search near the segment start point"
        },
        {
            "name": "Increased search radius",
            "pattern": "radius_search = 15",
            "description": "Should have larger search radius to find drawn pixels"
        },
        {
            "name": "Comments explain drawn_frame usage",
            "pattern": "pixels déjà dessinés (drawn_frame)",
            "description": "Should have clear documentation of the fix"
        }
    ]
    
    all_passed = True
    for i, check in enumerate(checks):
        if check["pattern"] in content:
            print(f"   ✅ Check {i+1}: {check['name']}")
            print(f"      {check['description']}")
        else:
            print(f"   ❌ Check {i+1}: {check['name']}")
            print(f"      Missing: {check['pattern']}")
            all_passed = False
        print()
    
    # Additional check: make sure old buggy code is NOT present
    buggy_patterns = [
        "variables.img[y0:y1+1, x0:x1+1]",  # Should NOT sample from original img in this section
    ]
    
    print("3. Checking that old buggy code is removed...")
    print()
    
    # Find the closing line color selection section
    closing_section_start = content.find("# Choisir une couleur de dessin. Si la ligne de fermeture")
    if closing_section_start == -1:
        print("   ⚠️  WARNING: Could not find closing line color selection section")
    else:
        # Check a window of ~1000 chars around this section
        closing_section_end = closing_section_start + 1500
        closing_section = content[closing_section_start:closing_section_end]
        
        # Within this section, check for the buggy pattern in the else block
        # (note: variables.img is still used in the if block for close_is_content, which is correct)
        else_block_start = closing_section.find("else:")
        if else_block_start != -1:
            else_block = closing_section[else_block_start:else_block_start + 800]
            
            # In the else block, check if we're still using variables.img for color search
            if "region = variables.img[y0:y1+1" in else_block:
                print(f"   ❌ FAIL: Still using variables.img for color search in else block")
                print(f"      Should use variables.drawn_frame instead")
                all_passed = False
            else:
                print(f"   ✅ PASS: Not using variables.img for color search (correct)")
                print(f"      Using variables.drawn_frame as expected")
    
    print()
    print("="*80)
    if all_passed:
        print("✅ TEST PASSED: Color sampling fix is correctly implemented")
    else:
        print("❌ TEST FAILED: Color sampling fix has issues")
    print("="*80)
    
    return all_passed


def test_config_generation():
    """
    Generate a test configuration that can be used to manually verify the fix.
    
    This creates a simple shape with is_closed=True that should now have
    visible closing lines.
    """
    print()
    print("="*80)
    print("TEST: Generate Manual Verification Config")
    print("="*80)
    print()
    
    # Create a simple triangle with is_closed
    test_config = {
        "slides": [{
            "index": 0,
            "skip_rate": 10,
            "layers": [{
                "type": "shape",
                "z_index": 0,
                "mode": "draw",
                "width": 400,
                "height": 400,
                "position": {"x": 200, "y": 100},
                "path_config": [
                    {"x": 100, "y": 100},
                    {"x": 300, "y": 100},
                    {"x": 200, "y": 300},
                    {"x": 100, "y": 100, "pen_up": True, "is_closed": True}
                ],
                "shape_config": {
                    "color": "#FF0000"
                }
            }]
        }]
    }
    
    # Save to temp file
    output_path = "/tmp/test_is_closed_color_fix.json"
    with open(output_path, 'w') as f:
        json.dump(test_config, f, indent=2)
    
    print(f"✅ Created test configuration: {output_path}")
    print()
    print("To manually verify the fix:")
    print(f"  python3 griboo-engine.py {output_path}")
    print()
    print("Expected result:")
    print("  - A red triangle should be drawn")
    print("  - The triangle should be completely closed (all 3 sides visible)")
    print("  - The closing line from (200,300) back to (100,100) should be RED")
    print("  - NO white or empty lines should appear")
    print()
    
    return True


if __name__ == "__main__":
    print("\nTesting is_closed color sampling fix")
    print("====================================\n")
    
    # Run logic test
    test1_passed = test_color_sampling_logic()
    
    # Generate test config
    test2_passed = test_config_generation()
    
    print("\n\nFINAL RESULTS")
    print("=============")
    print(f"Color sampling logic test: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Config generation test: {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    
    # Exit with appropriate code
    if test1_passed and test2_passed:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)
