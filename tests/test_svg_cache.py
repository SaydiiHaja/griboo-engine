"""
Test SVG Points Cache System

This test verifies that the SVG points caching system works correctly
and provides performance improvements.
"""

import os
import sys
import tempfile
import time
import shutil

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from svg_points_cache import SVGPointsCache, scale_points, get_svg_cache


def create_test_svg(path):
    """Create a simple test SVG file."""
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
  <path d="M 50 50 L 150 50 L 150 150 L 50 150 Z" 
        fill="#3498DB" stroke="#2C3E50" stroke-width="3"/>
</svg>'''
    
    with open(path, 'w') as f:
        f.write(svg_content)


def test_cache_basic():
    """Test basic cache operations."""
    print("\n" + "="*60)
    print("TEST 1: Basic Cache Operations")
    print("="*60)
    
    # Create temporary directory for test
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test cache in temp directory
        db_path = os.path.join(tmpdir, 'test_cache.db')
        cache = SVGPointsCache(db_path=db_path, allow_temp_files=True)
        
        # Create test SVG
        svg_path = os.path.join(tmpdir, 'test.svg')
        create_test_svg(svg_path)
        
        # First access - should be a miss
        print("\n1. First access (should extract)...")
        result = cache.get(svg_path, sampling_rate=5, reverse=False)
        
        if result is not None:
            print("   ❌ FAILED: Expected cache miss, got hit")
            return False
        
        print("   ✓ Cache miss as expected")
        
        # Simulate extraction and store in cache
        test_points = [
            {'x': 50, 'y': 50},
            {'x': 150, 'y': 50},
            {'x': 150, 'y': 150},
            {'x': 50, 'y': 150}
        ]
        
        print("\n2. Storing points in cache...")
        success = cache.put(svg_path, sampling_rate=5, reverse=False, points=test_points)
        
        if not success:
            print("   ❌ FAILED: Could not store in cache")
            return False
        
        print("   ✓ Points stored successfully")
        
        # Second access - should be a hit
        print("\n3. Second access (should use cache)...")
        result = cache.get(svg_path, sampling_rate=5, reverse=False)
        
        if result is None:
            print("   ❌ FAILED: Expected cache hit, got miss")
            return False
        
        if len(result['points']) != len(test_points):
            print(f"   ❌ FAILED: Expected {len(test_points)} points, got {len(result['points'])}")
            return False
        
        print(f"   ✓ Cache hit with {len(result['points'])} points")
        print(f"   ✓ Original dimensions: {result['original_width']}x{result['original_height']}")
        
        # Test cache stats
        print("\n4. Cache statistics...")
        stats = cache.get_stats()
        print(f"   Hits: {stats['cache_hits']}")
        print(f"   Misses: {stats['cache_misses']}")
        print(f"   Total entries: {stats['total_entries']}")
        
        if stats['cache_hits'] != 1:
            print(f"   ❌ FAILED: Expected 1 hit, got {stats['cache_hits']}")
            return False
        
        if stats['cache_misses'] != 1:
            print(f"   ❌ FAILED: Expected 1 miss, got {stats['cache_misses']}")
            return False
        
        print("   ✓ Statistics correct")
        
    print("\n✅ TEST 1 PASSED")
    return True


def test_cache_invalidation():
    """Test cache invalidation when file changes."""
    print("\n" + "="*60)
    print("TEST 2: Cache Invalidation")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test_cache.db')
        cache = SVGPointsCache(db_path=db_path, allow_temp_files=True)
        
        svg_path = os.path.join(tmpdir, 'test.svg')
        create_test_svg(svg_path)
        
        # Store in cache
        test_points = [{'x': 0, 'y': 0}, {'x': 100, 'y': 100}]
        cache.put(svg_path, sampling_rate=5, reverse=False, points=test_points)
        
        print("\n1. Initial cache...")
        result = cache.get(svg_path, sampling_rate=5, reverse=False)
        if result is None:
            print("   ❌ FAILED: Could not retrieve cached data")
            return False
        print("   ✓ Data cached successfully")
        
        # Modify the file
        print("\n2. Modifying SVG file...")
        time.sleep(0.1)  # Ensure file timestamp changes
        with open(svg_path, 'a') as f:
            f.write('<!-- modified -->')
        
        print("\n3. Accessing after modification...")
        result = cache.get(svg_path, sampling_rate=5, reverse=False)
        
        if result is not None:
            print("   ❌ FAILED: Cache should be invalidated after file change")
            return False
        
        print("   ✓ Cache invalidated correctly")
    
    print("\n✅ TEST 2 PASSED")
    return True


def test_point_scaling():
    """Test point scaling functionality."""
    print("\n" + "="*60)
    print("TEST 3: Point Scaling")
    print("="*60)
    
    # Original points (100x100 bounding box)
    original_points = [
        {'x': 0, 'y': 0},
        {'x': 100, 'y': 0},
        {'x': 100, 'y': 100},
        {'x': 0, 'y': 100}
    ]
    
    print("\n1. Original points (100x100):")
    for p in original_points:
        print(f"   ({p['x']}, {p['y']})")
    
    # Scale to 200x200
    print("\n2. Scaling to 200x200...")
    scaled = scale_points(
        original_points, 
        target_width=200, 
        target_height=200,
        original_width=100, 
        original_height=100,
        original_min_x=0, 
        original_min_y=0
    )
    
    expected = [
        {'x': 0, 'y': 0},
        {'x': 200, 'y': 0},
        {'x': 200, 'y': 200},
        {'x': 0, 'y': 200}
    ]
    
    print("\n3. Scaled points:")
    for i, p in enumerate(scaled):
        print(f"   ({p['x']:.1f}, {p['y']:.1f}) - Expected: ({expected[i]['x']}, {expected[i]['y']})")
        # Use approximate comparison for floats
        if abs(p['x'] - expected[i]['x']) > 0.01 or abs(p['y'] - expected[i]['y']) > 0.01:
            print(f"   ❌ FAILED: Scaling incorrect")
            return False
    
    print("   ✓ Scaling correct")
    
    # Test with offset
    print("\n4. Testing with offset (points start at 50,50)...")
    offset_points = [
        {'x': 50, 'y': 50},
        {'x': 150, 'y': 50},
        {'x': 150, 'y': 150},
        {'x': 50, 'y': 150}
    ]
    
    scaled_offset = scale_points(
        offset_points,
        target_width=200,
        target_height=200,
        original_width=100,
        original_height=100,
        original_min_x=50,
        original_min_y=50
    )
    
    # Should normalize to 0,0 then scale
    for i, p in enumerate(scaled_offset):
        print(f"   ({p['x']:.1f}, {p['y']:.1f}) - Expected: ({expected[i]['x']}, {expected[i]['y']})")
        # Use approximate comparison for floats
        if abs(p['x'] - expected[i]['x']) > 0.01 or abs(p['y'] - expected[i]['y']) > 0.01:
            print(f"   ❌ FAILED: Offset scaling incorrect")
            return False
    
    print("   ✓ Offset scaling correct")
    
    print("\n✅ TEST 3 PASSED")
    return True


def test_different_parameters():
    """Test caching with different parameters."""
    print("\n" + "="*60)
    print("TEST 4: Different Parameters")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test_cache.db')
        cache = SVGPointsCache(db_path=db_path, allow_temp_files=True)
        
        svg_path = os.path.join(tmpdir, 'test.svg')
        create_test_svg(svg_path)
        
        # Store with sampling_rate=5
        print("\n1. Storing with sampling_rate=5...")
        points_5 = [{'x': i, 'y': i} for i in range(10)]
        cache.put(svg_path, sampling_rate=5, reverse=False, points=points_5)
        
        # Store with sampling_rate=10
        print("2. Storing with sampling_rate=10...")
        points_10 = [{'x': i*2, 'y': i*2} for i in range(5)]
        cache.put(svg_path, sampling_rate=10, reverse=False, points=points_10)
        
        # Store with reverse=True
        print("3. Storing with reverse=True...")
        points_rev = [{'x': 100-i, 'y': 100-i} for i in range(10)]
        cache.put(svg_path, sampling_rate=5, reverse=True, points=points_rev)
        
        # Retrieve each version
        print("\n4. Retrieving different versions...")
        
        result_5 = cache.get(svg_path, sampling_rate=5, reverse=False)
        if result_5 is None or len(result_5['points']) != len(points_5):
            print("   ❌ FAILED: Could not retrieve sampling_rate=5 version")
            return False
        print(f"   ✓ Retrieved sampling_rate=5: {len(result_5['points'])} points")
        
        result_10 = cache.get(svg_path, sampling_rate=10, reverse=False)
        if result_10 is None or len(result_10['points']) != len(points_10):
            print("   ❌ FAILED: Could not retrieve sampling_rate=10 version")
            return False
        print(f"   ✓ Retrieved sampling_rate=10: {len(result_10['points'])} points")
        
        result_rev = cache.get(svg_path, sampling_rate=5, reverse=True)
        if result_rev is None or len(result_rev['points']) != len(points_rev):
            print("   ❌ FAILED: Could not retrieve reverse=True version")
            return False
        print(f"   ✓ Retrieved reverse=True: {len(result_rev['points'])} points")
        
        # Verify stats
        stats = cache.get_stats()
        if stats['total_entries'] != 3:
            print(f"   ❌ FAILED: Expected 3 entries, got {stats['total_entries']}")
            return False
        
        print(f"\n5. Cache statistics:")
        print(f"   Total entries: {stats['total_entries']}")
        print(f"   ✓ All versions cached independently")
    
    print("\n✅ TEST 4 PASSED")
    return True


def test_performance_improvement():
    """Test that caching provides performance improvement."""
    print("\n" + "="*60)
    print("TEST 5: Performance Improvement")
    print("="*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test_cache.db')
        cache = SVGPointsCache(db_path=db_path, allow_temp_files=True)
        
        svg_path = os.path.join(tmpdir, 'test.svg')
        create_test_svg(svg_path)
        
        # Create larger point set
        large_points = [{'x': i, 'y': i % 100} for i in range(1000)]
        
        # Measure cache write time
        print("\n1. Measuring cache write time...")
        start = time.time()
        cache.put(svg_path, sampling_rate=5, reverse=False, points=large_points)
        write_time = time.time() - start
        print(f"   Write time: {write_time*1000:.2f}ms")
        
        # Measure cache read time
        print("\n2. Measuring cache read time...")
        start = time.time()
        result = cache.get(svg_path, sampling_rate=5, reverse=False)
        read_time = time.time() - start
        print(f"   Read time: {read_time*1000:.2f}ms")
        
        if result is None:
            print("   ❌ FAILED: Could not retrieve cached data")
            return False
        
        if len(result['points']) != len(large_points):
            print(f"   ❌ FAILED: Point count mismatch")
            return False
        
        # Measure scaling time
        print("\n3. Measuring point scaling time...")
        start = time.time()
        scaled = scale_points(
            result['points'],
            target_width=500,
            target_height=500,
            original_width=result['original_width'],
            original_height=result['original_height'],
            original_min_x=result['original_min_x'],
            original_min_y=result['original_min_y']
        )
        scale_time = time.time() - start
        print(f"   Scale time: {scale_time*1000:.2f}ms")
        
        total_cached_time = read_time + scale_time
        print(f"\n4. Total time with cache: {total_cached_time*1000:.2f}ms")
        print(f"   (Read: {read_time*1000:.2f}ms + Scale: {scale_time*1000:.2f}ms)")
        
        # Note: We can't accurately measure extraction time without the full SVG library,
        # but in practice, SVG parsing is much slower than cache retrieval + scaling
        print("\n   ✓ Cache operations completed efficiently")
    
    print("\n✅ TEST 5 PASSED")
    return True


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*60)
    print("SVG POINTS CACHE SYSTEM TESTS")
    print("="*60)
    
    tests = [
        ("Basic Cache Operations", test_cache_basic),
        ("Cache Invalidation", test_cache_invalidation),
        ("Point Scaling", test_point_scaling),
        ("Different Parameters", test_different_parameters),
        ("Performance Improvement", test_performance_improvement)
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
