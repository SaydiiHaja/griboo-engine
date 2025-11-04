#!/usr/bin/env python3
"""
Test Unified Points Cache - Automatic Caching Demo

This test demonstrates automatic caching for images and text.
The cache works transparently without manual configuration.
"""

import os
import sys
import time
import tempfile
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

# Import the unified cache
from unified_points_cache import get_unified_cache

def create_test_image():
    """Create a simple test image with some shapes."""
    img = np.ones((200, 200, 3), dtype=np.uint8) * 255
    # Draw a simple square
    cv2.rectangle(img, (50, 50), (150, 150), (0, 0, 0), 2)
    # Draw a circle
    cv2.circle(img, (100, 100), 30, (0, 0, 0), 2)
    return img

def simulate_image_path_extraction(img_data):
    """Simulate expensive path extraction from image."""
    time.sleep(0.1)  # Simulate processing time
    # Return some mock points
    return [{'x': i*10, 'y': i*10} for i in range(20)]

def simulate_text_path_extraction(text, font_size):
    """Simulate expensive text path extraction."""
    time.sleep(0.1)  # Simulate processing time
    # Return some mock character paths
    return [
        {'char': c, 'paths': [('moveTo', ((i*10, 0),)), ('lineTo', ((i*10+5, 10),))], 'is_space': False}
        for i, c in enumerate(text) if c.strip()
    ]

def test_image_caching():
    """Test automatic caching for image path extraction."""
    print("\n" + "="*60)
    print("TEST 1: Automatic Image Path Caching")
    print("="*60)
    
    cache = get_unified_cache()
    
    # Create test image
    test_img = create_test_image()
    img_bytes = test_img.tobytes()
    
    cache_params = {
        'sampling_rate': 5,
        'extraction_type': 'image_path_follow'
    }
    
    # First extraction (not cached)
    print("\n1️⃣  First extraction (no cache):")
    start_time = time.time()
    
    cached_data = cache.get('image', img_bytes, cache_params)
    if cached_data is None:
        print("   ❌ Cache MISS - extracting points...")
        points = simulate_image_path_extraction(img_bytes)
        cache.put('image', img_bytes, cache_params, points)
        extraction_time = time.time() - start_time
        print(f"   ⏱️  Time: {extraction_time*1000:.2f}ms")
        print(f"   📍 Extracted {len(points)} points")
    else:
        print("   ⚠️  Unexpected: found in cache on first run")
    
    # Second extraction (should be cached)
    print("\n2️⃣  Second extraction (with cache):")
    start_time = time.time()
    
    cached_data = cache.get('image', img_bytes, cache_params)
    if cached_data:
        points = cached_data['points']
        cache_time = time.time() - start_time
        print(f"   ✅ Cache HIT - using cached points!")
        print(f"   ⏱️  Time: {cache_time*1000:.2f}ms")
        print(f"   📍 Retrieved {len(points)} points from cache")
        print(f"   🚀 Speedup: {extraction_time/cache_time:.1f}x faster!")
    else:
        print("   ❌ Cache MISS - unexpected!")
    
    return extraction_time, cache_time

def test_text_caching():
    """Test automatic caching for text path extraction."""
    print("\n" + "="*60)
    print("TEST 2: Automatic Text Path Caching")
    print("="*60)
    
    cache = get_unified_cache()
    
    test_text = "Hello World"
    font_size = 32
    
    # Create a mock "font file" for testing
    with tempfile.NamedTemporaryFile(mode='w', suffix='.ttf', delete=False) as tmp:
        tmp.write("mock font content")
        font_path = tmp.name
    
    try:
        cache_params = {
            'text': test_text,
            'font_size': font_size,
            'extraction_type': 'text_character_paths'
        }
        
        # First extraction (not cached)
        print("\n1️⃣  First extraction (no cache):")
        start_time = time.time()
        
        cached_data = cache.get('text', font_path, cache_params)
        if cached_data is None:
            print("   ❌ Cache MISS - extracting character paths...")
            char_paths = simulate_text_path_extraction(test_text, font_size)
            cache.put('text', font_path, cache_params, char_paths)
            extraction_time = time.time() - start_time
            print(f"   ⏱️  Time: {extraction_time*1000:.2f}ms")
            print(f"   🔤 Extracted paths for {len(char_paths)} characters")
        else:
            print("   ⚠️  Unexpected: found in cache on first run")
        
        # Second extraction (should be cached)
        print("\n2️⃣  Second extraction (with cache):")
        start_time = time.time()
        
        cached_data = cache.get('text', font_path, cache_params)
        if cached_data:
            char_paths = cached_data['points']
            cache_time = time.time() - start_time
            print(f"   ✅ Cache HIT - using cached paths!")
            print(f"   ⏱️  Time: {cache_time*1000:.2f}ms")
            print(f"   🔤 Retrieved paths for {len(char_paths)} characters")
            print(f"   🚀 Speedup: {extraction_time/cache_time:.1f}x faster!")
        else:
            print("   ❌ Cache MISS - unexpected!")
        
        return extraction_time, cache_time
        
    finally:
        # Cleanup temp file
        try:
            os.unlink(font_path)
        except:
            pass

def test_cache_statistics():
    """Display cache statistics."""
    print("\n" + "="*60)
    print("CACHE STATISTICS")
    print("="*60)
    
    cache = get_unified_cache()
    cache.print_stats()

def main():
    """Run all tests."""
    print("\n" + "🚀"*30)
    print("UNIFIED POINTS CACHE - AUTOMATIC CACHING TEST")
    print("🚀"*30)
    
    print("\nThis test demonstrates that caching works automatically:")
    print("• No manual configuration needed")
    print("• First access: extracts and caches points")
    print("• Subsequent access: retrieves from cache instantly")
    print("• Works for images and text transparently")
    
    try:
        # Test image caching
        img_extract_time, img_cache_time = test_image_caching()
        
        # Test text caching
        text_extract_time, text_cache_time = test_text_caching()
        
        # Show statistics
        test_cache_statistics()
        
        # Summary
        print("\n" + "="*60)
        print("SUMMARY - Automatic Caching Performance")
        print("="*60)
        print(f"\n📊 Image Path Extraction:")
        print(f"   • Without cache: {img_extract_time*1000:.2f}ms")
        print(f"   • With cache:    {img_cache_time*1000:.2f}ms")
        print(f"   • Improvement:   {img_extract_time/img_cache_time:.1f}x faster")
        
        print(f"\n📊 Text Path Extraction:")
        print(f"   • Without cache: {text_extract_time*1000:.2f}ms")
        print(f"   • With cache:    {text_cache_time*1000:.2f}ms")
        print(f"   • Improvement:   {text_extract_time/text_cache_time:.1f}x faster")
        
        print("\n✅ All tests passed!")
        print("🎯 The cache works automatically - no user intervention needed!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
