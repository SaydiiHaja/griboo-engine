#!/usr/bin/env python3
"""
Test to verify that path_extractor module is now available and working
"""

import os
import sys

# Add docs directory to path (same as in whiteboard_animator.py)
docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
if os.path.exists(docs_dir) and docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

def test_path_extractor_import():
    """Test that path_extractor can be imported"""
    print("="*60)
    print("TEST 1: Importing path_extractor module")
    print("="*60)
    
    try:
        from path_extractor import extract_path_points, extract_svg_colors
        print("✅ path_extractor module imported successfully!")
        print("✅ Available functions: extract_path_points, extract_svg_colors")
        return True
    except ImportError as e:
        print(f"❌ Failed to import path_extractor: {e}")
        return False

def test_extract_svg_points():
    """Test extracting points from an SVG file"""
    print("\n" + "="*60)
    print("TEST 2: Extracting points from SVG")
    print("="*60)
    
    try:
        from path_extractor import extract_path_points, extract_svg_colors
        
        # Use a test SVG file
        svg_path = os.path.join(os.path.dirname(__file__), 'doodle', 'arrow.svg')
        
        if not os.path.exists(svg_path):
            print(f"⚠️  Test SVG file not found: {svg_path}")
            return False
        
        print(f"📄 Testing with file: {svg_path}")
        
        # Extract points
        points = extract_path_points(svg_path, sampling_rate=10, reverse=False)
        
        if not points:
            print("❌ No points extracted")
            return False
        
        print(f"✅ Extracted {len(points)} points")
        print(f"   First point: x={points[0]['x']}, y={points[0]['y']}")
        print(f"   Last point:  x={points[-1]['x']}, y={points[-1]['y']}")
        
        # Test reverse parameter
        points_reversed = extract_path_points(svg_path, sampling_rate=10, reverse=True)
        print(f"✅ Reverse extraction: {len(points_reversed)} points")
        
        # Extract colors
        colors = extract_svg_colors(svg_path)
        if colors:
            print(f"✅ Colors extracted:")
            if 'stroke' in colors:
                print(f"   Stroke: {colors['stroke']}")
            if 'fill' in colors:
                print(f"   Fill: {colors['fill']}")
        else:
            print("   No colors found in SVG")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multiple_svg_files():
    """Test with multiple SVG files"""
    print("\n" + "="*60)
    print("TEST 3: Testing with multiple SVG files")
    print("="*60)
    
    try:
        from path_extractor import extract_path_points
        
        doodle_dir = os.path.join(os.path.dirname(__file__), 'doodle')
        svg_files = [f for f in os.listdir(doodle_dir) if f.endswith('.svg')]
        
        if not svg_files:
            print("⚠️  No SVG files found in doodle directory")
            return False
        
        print(f"📂 Found {len(svg_files)} SVG files in doodle directory")
        
        success_count = 0
        for svg_file in svg_files[:5]:  # Test first 5 files
            svg_path = os.path.join(doodle_dir, svg_file)
            try:
                points = extract_path_points(svg_path, sampling_rate=10)
                print(f"   ✅ {svg_file}: {len(points)} points")
                success_count += 1
            except Exception as e:
                print(f"   ⚠️  {svg_file}: {str(e)[:50]}")
        
        print(f"\n✅ Successfully processed {success_count}/{len(svg_files[:5])} files")
        return success_count > 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("\n" + "🧪 "*20)
    print("PATH_EXTRACTOR MODULE TEST SUITE")
    print("🧪 "*20 + "\n")
    
    results = []
    
    # Run tests
    results.append(("Import path_extractor", test_path_extractor_import()))
    results.append(("Extract SVG points", test_extract_svg_points()))
    results.append(("Multiple SVG files", test_multiple_svg_files()))
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*60)
    print(f"TOTAL: {passed}/{total} tests passed")
    print("="*60)
    
    return all(result for _, result in results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
