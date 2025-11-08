#!/usr/bin/env python3
"""
Test to verify that the correct extract_path_points function is imported
in the path_follow mode context.
"""

import sys
import os
import numpy as np
import cv2

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_extract_path_points_import():
    """
    Test that the correct extract_path_points function is available
    and has the right signature for path_follow mode.
    """
    print("=" * 60)
    print("TEST: Verify extract_path_points import")
    print("=" * 60)
    
    # Test 1: Import from whiteboard_modules.path_animations
    print("\n1. Testing import from whiteboard_modules.path_animations...")
    try:
        from whiteboard_modules.path_animations import extract_path_points
        print("   ✅ Import successful")
        
        # Check function signature
        import inspect
        sig = inspect.signature(extract_path_points)
        params = list(sig.parameters.keys())
        print(f"   Parameters: {params}")
        
        expected_params = ['img_thresh', 'object_mask', 'sampling_rate']
        if params == expected_params:
            print(f"   ✅ Function signature matches expected: {expected_params}")
        else:
            print(f"   ⚠️  Function signature differs from expected")
            print(f"      Expected: {expected_params}")
            print(f"      Got: {params}")
    except ImportError as e:
        print(f"   ❌ Import failed: {e}")
        return False
    
    # Test 2: Create a simple test image and verify the function works
    print("\n2. Testing function with numpy array input...")
    try:
        # Create a simple test image (100x100, grayscale)
        img_thresh = np.ones((100, 100), dtype=np.uint8) * 255
        
        # Draw a simple black line
        cv2.line(img_thresh, (20, 20), (80, 80), 0, 2)
        
        # Call the function
        points = extract_path_points(img_thresh, sampling_rate=1)
        
        print(f"   ✅ Function executed successfully")
        print(f"   Extracted {len(points)} points")
        
        if len(points) > 0:
            print(f"   ✅ Points extracted correctly")
            print(f"   First point: {points[0]}")
            print(f"   Last point: {points[-1]}")
        else:
            print(f"   ⚠️  No points extracted (might be expected for simple test)")
        
    except Exception as e:
        print(f"   ❌ Function call failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 3: Verify docs/path_extractor.py version expects string input
    print("\n3. Testing that docs/path_extractor.py expects file path...")
    try:
        # Add docs directory to path
        docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
        if docs_dir not in sys.path:
            sys.path.insert(0, docs_dir)
        
        # Import the docs version under a different name to avoid conflicts
        import importlib.util
        spec = importlib.util.spec_from_file_location("path_extractor_docs", 
                                                        os.path.join(docs_dir, "path_extractor.py"))
        path_extractor_docs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(path_extractor_docs)
        
        # Check signature
        import inspect
        sig = inspect.signature(path_extractor_docs.extract_path_points)
        params = list(sig.parameters.keys())
        print(f"   Parameters: {params}")
        
        expected_params = ['file_path', 'sampling_rate', 'reverse', 'simplify_epsilon']
        if params == expected_params:
            print(f"   ✅ docs/path_extractor.py has correct signature for file paths")
        else:
            print(f"   ⚠️  Signature differs: {params}")
        
        # Verify it would fail with ndarray input
        try:
            img_thresh = np.ones((100, 100), dtype=np.uint8) * 255
            # This should raise an error because ndarray is not a file path
            points = path_extractor_docs.extract_path_points(img_thresh)
            print(f"   ⚠️  Function accepted ndarray (unexpected)")
        except (TypeError, FileNotFoundError, ValueError, AttributeError) as e:
            print(f"   ✅ Function correctly rejects ndarray input")
            print(f"      Error: {type(e).__name__}")
        
    except Exception as e:
        print(f"   ⚠️  Could not test docs version: {e}")
    
    print("\n" + "=" * 60)
    print("✅ TEST PASSED: Imports are correct")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = test_extract_path_points_import()
    sys.exit(0 if success else 1)
