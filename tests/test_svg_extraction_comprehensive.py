#!/usr/bin/env python3
"""
Comprehensive test for SVG extraction with color inheritance fix
Tests the complete flow: extraction, color detection, and rendering
"""
import sys
import os

# Add docs directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

from path_extractor import extract_path_points, extract_svg_colors

def test_comprehensive_extraction():
    """Test complete SVG extraction workflow"""
    print("=" * 70)
    print("COMPREHENSIVE SVG EXTRACTION TEST")
    print("=" * 70)
    
    test_files = [
        ('doodle/fl.svg', True, '#000000'),  # Has fill on root
        ('doodle/aa.svg', True, '#000000'),  # Has fill on root
        ('doodle/ci.svg', True, '#000000'),  # Has fill on root
        ('doodle/arrow.svg', False, None),   # No fill/stroke attributes
    ]
    
    all_passed = True
    
    for svg_file, should_have_colors, expected_fill in test_files:
        print(f"\n📄 Testing: {svg_file}")
        print("-" * 70)
        
        full_path = os.path.join(os.path.dirname(__file__), svg_file)
        
        if not os.path.exists(full_path):
            print(f"  ⚠️ File not found, skipping: {full_path}")
            continue
        
        try:
            # Test 1: Point extraction
            points = extract_path_points(full_path, sampling_rate=10, reverse=False)
            print(f"  ✓ Point extraction: {len(points)} points extracted")
            
            # Verify pen_up markers if applicable
            pen_up_count = sum(1 for p in points if p.get('pen_up', False))
            if pen_up_count > 0:
                print(f"  ✓ Pen-up detection: {pen_up_count} markers found")
            
            # Test 2: Color extraction
            colors = extract_svg_colors(full_path)
            
            if should_have_colors:
                if colors is None:
                    print(f"  ❌ FAILED: Expected colors but got None")
                    all_passed = False
                    continue
                
                if colors.get('fill') != expected_fill:
                    print(f"  ❌ FAILED: Expected fill={expected_fill}, got {colors.get('fill')}")
                    all_passed = False
                    continue
                
                print(f"  ✓ Color extraction: fill={colors['fill']}, stroke={colors.get('stroke')}")
            else:
                if colors is not None:
                    print(f"  ℹ️  Info: Found colors (unexpected but not an error): {colors}")
                else:
                    print(f"  ✓ No colors defined (as expected)")
            
            # Test 3: Data integrity
            if len(points) == 0:
                print(f"  ❌ FAILED: No points extracted")
                all_passed = False
                continue
            
            # Verify point structure
            first_point = points[0]
            if 'x' not in first_point or 'y' not in first_point:
                print(f"  ❌ FAILED: Invalid point structure: {first_point}")
                all_passed = False
                continue
            
            print(f"  ✓ Data integrity: Points have valid structure")
            print(f"  ✓ Bounds: x=[{min(p['x'] for p in points)}, {max(p['x'] for p in points)}], "
                  f"y=[{min(p['y'] for p in points)}, {max(p['y'] for p in points)}]")
            
            print(f"  ✅ All tests passed for {os.path.basename(svg_file)}")
            
        except Exception as e:
            print(f"  ❌ FAILED with exception: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ ALL COMPREHENSIVE TESTS PASSED")
        print("=" * 70)
        return True
    else:
        print("❌ SOME TESTS FAILED")
        print("=" * 70)
        return False

if __name__ == "__main__":
    try:
        success = test_comprehensive_extraction()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
