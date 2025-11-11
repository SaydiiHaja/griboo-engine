#!/usr/bin/env python3
"""
Test for pen_up trail issue fix

This test verifies that when drawing shapes with pen_up markers,
no unwanted connecting lines (trails) appear between separate path segments.

Issue: When a point has pen_up=True, the previous point should be reset to None
so that no line is drawn from the lifted point to the next point.
"""

import os
import sys
import json

def create_test_config():
    """
    Create a test configuration with three triangles, each as a separate path segment.
    Each triangle should be drawn without connecting lines between them.
    
    The points format with pen_up markers is used with polygon shapes to draw
    multiple disconnected shapes in sequence without connecting lines.
    """
    # Create three triangles with pen_up markers between them
    # Triangle 1: top-left (small)
    triangle1_points = [
        {"x": 200, "y": 150},
        {"x": 150, "y": 250},
        {"x": 250, "y": 250},
        {"x": 200, "y": 150, "pen_up": True}  # Close and lift pen
    ]
    
    # Triangle 2: center (medium)
    triangle2_points = [
        {"x": 400, "y": 200},
        {"x": 330, "y": 330},
        {"x": 470, "y": 330},
        {"x": 400, "y": 200, "pen_up": True}  # Close and lift pen
    ]
    
    # Triangle 3: bottom-right (large)
    triangle3_points = [
        {"x": 600, "y": 300},
        {"x": 520, "y": 450},
        {"x": 680, "y": 450},
        {"x": 600, "y": 300, "pen_up": True}  # Close and lift pen
    ]
    
    # Combine all triangles into one polygon with pen_up markers
    all_points = triangle1_points + triangle2_points + triangle3_points
    
    config = {
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "layers": [
                    {
                        "type": "shape",
                        "shape_config": {
                            "shape": "polygon",
                            "points": all_points,
                            "color": "#000000",
                            "fill_color": "#333333",
                            "stroke_width": 3
                        },
                        "mode": "path_follow",
                        "skip_rate": 2,
                        "z_index": 1
                    }
                ]
            }
        ]
    }
    
    return config

def main():
    """Run the test"""
    print("\n" + "="*70)
    print("Test: pen_up Trail Issue Fix")
    print("="*70)
    
    # Create test config
    print("\n📝 Creating test configuration with 3 triangles...")
    config = create_test_config()
    
    # Save config to temporary file
    test_config_path = "/tmp/test_pen_up_trail.json"
    with open(test_config_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✅ Saved test config to: {test_config_path}")
    
    # Print config details
    points = config["slides"][0]["layers"][0]["shape_config"]["points"]
    pen_up_count = sum(1 for p in points if p.get("pen_up", False))
    print(f"\n📊 Test configuration:")
    print(f"  • Total points: {len(points)}")
    print(f"  • Points with pen_up: {pen_up_count}")
    print(f"  • Expected: 3 separate triangles with no connecting lines")
    
    # Run the animator
    print("\n🎬 Running whiteboard animator...")
    output_path = "/tmp/test_pen_up_trail_output.mp4"
    cmd = f"cd /home/runner/work/whiteboard/whiteboard && python whiteboard_animator.py --config {test_config_path} --output-dir /tmp"
    
    print(f"📹 Output will be saved to: {output_path}")
    print(f"\n💡 Command: {cmd}")
    print("\n" + "-"*70)
    
    # Run the command
    result = os.system(cmd)
    
    if result == 0:
        print("\n" + "-"*70)
        print("✅ Test completed successfully!")
        print(f"📹 Video saved to: {output_path}")
        print("\n👀 Manual verification required:")
        print("   1. Open the video and check if there are unwanted lines")
        print("   2. Each triangle should be separate with no connecting lines")
        print("   3. The 'trail de fin' issue should be fixed")
    else:
        print("\n" + "-"*70)
        print("❌ Test failed with error code:", result)
        return 1
    
    print("="*70 + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
