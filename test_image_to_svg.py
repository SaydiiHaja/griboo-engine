"""
Test Image to SVG Converter

Tests the image_to_svg_converter functionality.
"""

import os
import sys
import tempfile
import numpy as np
import cv2

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from image_to_svg_converter import (
    detect_edges_canny, detect_edges_threshold,
    extract_contours, simplify_contour,
    contour_to_svg_path, create_svg,
    convert_image_to_svg
)


def create_test_image(path, shape='circle'):
    """Create a simple test image."""
    # Create white image
    img = np.ones((200, 200, 3), dtype=np.uint8) * 255
    
    if shape == 'circle':
        # Draw a black circle
        cv2.circle(img, (100, 100), 50, (0, 0, 0), -1)
    elif shape == 'rectangle':
        # Draw a black rectangle
        cv2.rectangle(img, (50, 50), (150, 150), (0, 0, 0), -1)
    elif shape == 'triangle':
        # Draw a black triangle
        pts = np.array([[100, 50], [50, 150], [150, 150]], np.int32)
        pts = pts.reshape((-1, 1, 2))
        cv2.fillPoly(img, [pts], (0, 0, 0))
    
    cv2.imwrite(path, img)
    return path


def test_edge_detection():
    """Test edge detection methods."""
    print("\n" + "="*60)
    print("TEST 1: Edge Detection")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test image
        img_path = os.path.join(tmpdir, 'test_circle.png')
        create_test_image(img_path, 'circle')
        
        # Load image
        print("\n1. Loading test image...")
        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        
        if image is None:
            print("   ❌ FAILED: Could not load test image")
            return False
        
        print(f"   ✓ Image loaded: {image.shape}")
        
        # Test Canny edge detection
        print("\n2. Testing Canny edge detection...")
        edges_canny = detect_edges_canny(image)
        edge_pixels = np.count_nonzero(edges_canny)
        
        if edge_pixels == 0:
            print("   ❌ FAILED: No edges detected with Canny")
            return False
        
        print(f"   ✓ Detected {edge_pixels} edge pixels")
        
        # Test threshold edge detection
        print("\n3. Testing threshold edge detection...")
        edges_threshold = detect_edges_threshold(image)
        edge_pixels = np.count_nonzero(edges_threshold)
        
        if edge_pixels == 0:
            print("   ❌ FAILED: No edges detected with threshold")
            return False
        
        print(f"   ✓ Detected {edge_pixels} edge pixels")
    
    print("\n✅ TEST 1 PASSED")
    return True


def test_contour_extraction():
    """Test contour extraction."""
    print("\n" + "="*60)
    print("TEST 2: Contour Extraction")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test image with rectangle
        img_path = os.path.join(tmpdir, 'test_rect.png')
        create_test_image(img_path, 'rectangle')
        
        # Load and process
        print("\n1. Loading and detecting edges...")
        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        edges = detect_edges_canny(image)
        
        # Extract contours
        print("\n2. Extracting contours...")
        contours = extract_contours(edges, min_area=50)
        
        if len(contours) == 0:
            print("   ❌ FAILED: No contours found")
            return False
        
        print(f"   ✓ Found {len(contours)} contour(s)")
        
        # Check contour properties
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            print(f"   Contour {i}: {len(contour)} points, area={area:.0f}, perimeter={perimeter:.0f}")
    
    print("\n✅ TEST 2 PASSED")
    return True


def test_contour_simplification():
    """Test contour simplification."""
    print("\n" + "="*60)
    print("TEST 3: Contour Simplification")
    print("="*60)
    
    # Create a complex contour (many points)
    print("\n1. Creating test contour...")
    points = []
    for i in range(100):
        angle = 2 * np.pi * i / 100
        x = int(100 + 50 * np.cos(angle))
        y = int(100 + 50 * np.sin(angle))
        points.append([[x, y]])
    
    contour = np.array(points, dtype=np.int32)
    print(f"   Original contour: {len(contour)} points")
    
    # Simplify with different factors
    print("\n2. Testing simplification...")
    
    for factor in [0.001, 0.005, 0.01]:
        simplified = simplify_contour(contour, factor)
        reduction = (1 - len(simplified) / len(contour)) * 100
        print(f"   Factor {factor}: {len(simplified)} points ({reduction:.1f}% reduction)")
        
        if len(simplified) >= len(contour):
            print(f"   ⚠️  Warning: Simplification didn't reduce points")
    
    print("\n✅ TEST 3 PASSED")
    return True


def test_svg_generation():
    """Test SVG generation."""
    print("\n" + "="*60)
    print("TEST 4: SVG Generation")
    print("="*60)
    
    # Create simple contour (square)
    print("\n1. Creating test contour (square)...")
    contour = np.array([
        [[50, 50]],
        [[150, 50]],
        [[150, 150]],
        [[50, 150]]
    ], dtype=np.int32)
    
    # Convert to SVG path
    print("\n2. Converting to SVG path...")
    path_data = contour_to_svg_path(contour)
    
    if not path_data:
        print("   ❌ FAILED: Empty path data")
        return False
    
    print(f"   ✓ Path data: {path_data}")
    
    # Check path components
    if not path_data.startswith('M'):
        print("   ❌ FAILED: Path should start with M (move)")
        return False
    
    if 'L' not in path_data:
        print("   ❌ FAILED: Path should contain L (line)")
        return False
    
    if not path_data.endswith('Z'):
        print("   ❌ FAILED: Path should end with Z (close)")
        return False
    
    print("   ✓ Path structure valid")
    
    # Create full SVG
    print("\n3. Creating full SVG...")
    svg_content = create_svg([contour], 200, 200)
    
    if '<?xml' not in svg_content:
        print("   ❌ FAILED: SVG should have XML declaration")
        return False
    
    if '<svg' not in svg_content:
        print("   ❌ FAILED: SVG should have svg tag")
        return False
    
    if '<path' not in svg_content:
        print("   ❌ FAILED: SVG should have path tag")
        return False
    
    print("   ✓ SVG structure valid")
    
    print("\n✅ TEST 4 PASSED")
    return True


def test_full_conversion():
    """Test full image to SVG conversion."""
    print("\n" + "="*60)
    print("TEST 5: Full Conversion")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test image
        img_path = os.path.join(tmpdir, 'test_triangle.png')
        svg_path = os.path.join(tmpdir, 'test_output.svg')
        
        print("\n1. Creating test image...")
        create_test_image(img_path, 'triangle')
        print(f"   ✓ Image created: {img_path}")
        
        # Convert to SVG
        print("\n2. Converting to SVG...")
        success = convert_image_to_svg(
            img_path, svg_path,
            edge_method='canny',
            threshold=127,
            simplify_factor=0.001,
            min_area=50
        )
        
        if not success:
            print("   ❌ FAILED: Conversion failed")
            return False
        
        print("   ✓ Conversion successful")
        
        # Verify output file exists
        print("\n3. Verifying output...")
        if not os.path.exists(svg_path):
            print("   ❌ FAILED: Output SVG file not created")
            return False
        
        print(f"   ✓ Output file exists: {svg_path}")
        
        # Verify SVG content
        with open(svg_path, 'r') as f:
            content = f.read()
        
        if '<?xml' not in content:
            print("   ❌ FAILED: Invalid SVG (no XML declaration)")
            return False
        
        if '<svg' not in content:
            print("   ❌ FAILED: Invalid SVG (no svg tag)")
            return False
        
        if '<path' not in content:
            print("   ❌ FAILED: Invalid SVG (no paths)")
            return False
        
        print("   ✓ SVG content valid")
        
        # Check file sizes
        input_size = os.path.getsize(img_path)
        output_size = os.path.getsize(svg_path)
        print(f"\n4. File sizes:")
        print(f"   Input:  {input_size:,} bytes")
        print(f"   Output: {output_size:,} bytes")
        print(f"   Ratio:  {output_size/input_size:.2f}x")
    
    print("\n✅ TEST 5 PASSED")
    return True


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*60)
    print("IMAGE TO SVG CONVERTER TESTS")
    print("="*60)
    
    tests = [
        ("Edge Detection", test_edge_detection),
        ("Contour Extraction", test_contour_extraction),
        ("Contour Simplification", test_contour_simplification),
        ("SVG Generation", test_svg_generation),
        ("Full Conversion", test_full_conversion)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"\n❌ TEST FAILED WITH EXCEPTION: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"✅ Passed: {passed}/{len(tests)}")
    print(f"❌ Failed: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️  {failed} test(s) failed")
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
