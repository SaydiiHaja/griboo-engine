#!/usr/bin/env python3
"""
Test curved and circular arrow functionality.

This test verifies that:
1. Curved arrows can be rendered with various configurations
2. Circular arrows can be rendered with different parameters
3. The arrows are properly drawn on the canvas
4. Configuration options work as expected
"""

import os
import sys
import json
import tempfile
import shutil

# Test configuration for curved arrow
CURVED_ARROW_CONFIG = {
    "slides": [
        {
            "index": 0,
            "duration": 5,
            "layers": [
                {
                    "type": "shape",
                    "shape_config": {
                        "shape": "arrow",
                        "arrow_type": "curved",
                        "start": [300, 400],
                        "end": [900, 400],
                        "color": "#E74C3C",
                        "fill_color": "#F1948A",
                        "stroke_width": 5,
                        "arrow_size": 40,
                        "curve_offset": 0.4,
                        "curve_direction": "auto"
                    },
                    "z_index": 1,
                    "skip_rate": 8,
                    "mode": "draw"
                }
            ]
        }
    ]
}

# Test configuration for circular arrow
CIRCULAR_ARROW_CONFIG = {
    "slides": [
        {
            "index": 0,
            "duration": 5,
            "layers": [
                {
                    "type": "shape",
                    "shape_config": {
                        "shape": "arrow",
                        "arrow_type": "circular",
                        "position": {"x": 640, "y": 360},
                        "size": 150,
                        "color": "#3498DB",
                        "fill_color": "#85C1E9",
                        "stroke_width": 6,
                        "arrow_size": 35,
                        "num_arrows": 3,
                        "arc_angle": 100,
                        "gap_angle": 20,
                        "clockwise": True
                    },
                    "z_index": 1,
                    "skip_rate": 8,
                    "mode": "draw"
                }
            ]
        }
    ]
}

def run_test(config, test_name):
    """Run a test with the given configuration."""
    print(f"\n{'='*60}")
    print(f"🧪 Testing: {test_name}")
    print('='*60)
    
    # Create temporary config file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f, indent=2)
        config_path = f.name
    
    try:
        # Run whiteboard animator
        cmd = f'python whiteboard_animator.py --config {config_path} --split-len 15'
        print(f"📝 Running: {cmd}")
        
        exit_code = os.system(cmd)
        
        if exit_code == 0:
            print(f"✅ {test_name} - PASSED")
            
            # Check if video was created
            video_files = [f for f in os.listdir('save_videos') if f.endswith('.mp4')]
            if video_files:
                latest_video = max([os.path.join('save_videos', f) for f in video_files], 
                                 key=os.path.getctime)
                file_size = os.path.getsize(latest_video)
                print(f"   📹 Video created: {latest_video} ({file_size} bytes)")
                
                if file_size > 1000:  # At least 1KB
                    print(f"   ✓ Video file size is valid")
                    return True
                else:
                    print(f"   ⚠️ Video file seems too small")
                    return False
            else:
                print(f"   ⚠️ No video file found")
                return False
        else:
            print(f"❌ {test_name} - FAILED (exit code: {exit_code})")
            return False
            
    finally:
        # Cleanup
        if os.path.exists(config_path):
            os.unlink(config_path)

def main():
    """Run all arrow tests."""
    print("\n" + "="*60)
    print("🎯 Curved and Circular Arrow Test Suite")
    print("="*60)
    
    # Ensure save_videos directory exists
    os.makedirs('save_videos', exist_ok=True)
    
    results = []
    
    # Test 1: Curved Arrow
    results.append(run_test(CURVED_ARROW_CONFIG, "Curved Arrow"))
    
    # Test 2: Circular Arrow
    results.append(run_test(CIRCULAR_ARROW_CONFIG, "Circular Arrow (3 arrows)"))
    
    # Test 3: Curved Arrow with different direction
    config_up = CURVED_ARROW_CONFIG.copy()
    config_up["slides"][0]["layers"][0]["shape_config"]["curve_direction"] = "up"
    results.append(run_test(config_up, "Curved Arrow (up direction)"))
    
    # Test 4: Circular Arrow with 4 arrows
    config_4 = CIRCULAR_ARROW_CONFIG.copy()
    config_4["slides"][0]["layers"][0]["shape_config"]["num_arrows"] = 4
    results.append(run_test(config_4, "Circular Arrow (4 arrows)"))
    
    # Test 5: Counter-clockwise circular arrow
    config_ccw = CIRCULAR_ARROW_CONFIG.copy()
    config_ccw["slides"][0]["layers"][0]["shape_config"]["clockwise"] = False
    results.append(run_test(config_ccw, "Circular Arrow (counter-clockwise)"))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Results Summary")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️ Some tests failed")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
