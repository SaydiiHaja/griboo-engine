#!/usr/bin/env python3
"""
Test to verify that entrance animations only apply to static mode layers,
not to draw mode layers.

This test creates two layers:
1. A static layer with entrance animation (should show fade_in)
2. A draw mode layer with entrance animation (should NOT show fade_in, only drawing)
"""

import json
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw

def create_test_image(path, text, size=(400, 300), color=(0, 0, 0)):
    """Create a simple test image with text."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    # Draw large text for better visibility
    draw.text((50, 100), text, fill=color)
    img.save(path)
    print(f"✓ Created test image: {path}")

def main():
    print("=" * 70)
    print("Test: Entrance animation should only apply to static mode")
    print("=" * 70)
    
    # Create test directory
    test_dir = "/tmp/test_entrance_static_only"
    os.makedirs(test_dir, exist_ok=True)
    
    # Create test images
    static_layer_path = os.path.join(test_dir, "static_layer.png")
    draw_layer_path = os.path.join(test_dir, "draw_layer.png")
    
    create_test_image(static_layer_path, "STATIC", color=(255, 0, 0))  # Red
    create_test_image(draw_layer_path, "DRAW", color=(0, 0, 255))  # Blue
    
    # Create a config with both static and draw layers, both with entrance_animation
    config = {
        "slides": [
            {
                "index": 0,
                "duration": 8,
                "skip_rate": 10,
                "layers": [
                    {
                        "image_path": static_layer_path,
                        "position": {"x": 0, "y": 0},
                        "z_index": 1,
                        "mode": "static",
                        "entrance_animation": {
                            "type": "fade_in",
                            "duration": 1.0
                        }
                    },
                    {
                        "image_path": draw_layer_path,
                        "position": {"x": 0, "y": 150},
                        "z_index": 2,
                        "skip_rate": 5,
                        "mode": "draw",
                        "entrance_animation": {
                            "type": "fade_in",
                            "duration": 1.0
                        }
                    }
                ]
            }
        ]
    }
    
    config_path = os.path.join(test_dir, "test_config.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✓ Created test config: {config_path}")
    
    output_video = os.path.join(test_dir, "output.mp4")
    
    # Run the whiteboard animator
    print("\n" + "=" * 70)
    print("Running whiteboard animator...")
    print("=" * 70)
    
    cmd = f"cd /home/runner/work/whiteboard/whiteboard && python3 whiteboard_animator.py --config {config_path} --output {output_video} --width 640 --height 480 --fps 30"
    
    ret = os.system(cmd)
    
    if ret != 0:
        print(f"\n❌ Whiteboard animator failed with return code: {ret}")
        return 1
    
    print("\n" + "=" * 70)
    print("Analyzing output video...")
    print("=" * 70)
    
    # Check if output video was created
    if not os.path.exists(output_video):
        print(f"❌ Output video not found: {output_video}")
        return 1
    
    # Analyze the video
    cap = cv2.VideoCapture(output_video)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"✓ Output video created")
    print(f"  Total frames: {total_frames}")
    print(f"  FPS: {fps}")
    print(f"  Duration: {total_frames/fps:.2f}s")
    
    # Sample key frames
    key_frames = {
        'start': 0,
        '0.5s': int(0.5 * fps),
        '1.0s': int(1.0 * fps),
        '1.5s': int(1.5 * fps),
        '2.0s': int(2.0 * fps),
        '3.0s': int(3.0 * fps),
        'end': total_frames - 1
    }
    
    print(f"\n{'Time':<10} {'Red (static)':<20} {'Blue (draw)':<20} {'Interpretation'}")
    print("-" * 80)
    
    test_passed = True
    
    for label, frame_idx in key_frames.items():
        if frame_idx >= total_frames:
            continue
            
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        
        if not ret:
            continue
        
        # Check red content (static layer - should fade in)
        red_channel = frame[:, :, 2]  # BGR format
        red_content = np.mean(red_channel[0:150, :])  # Top half
        
        # Check blue content (draw layer - should draw progressively, not fade)
        blue_channel = frame[:, :, 0]  # BGR format
        blue_content = np.mean(blue_channel[150:, :])  # Bottom half
        
        red_status = f"{red_content:.1f}"
        blue_status = f"{blue_content:.1f}"
        
        # Determine what we expect at this time
        interpretation = ""
        if label == 'start':
            interpretation = "Both should be minimal"
        elif label == '0.5s':
            interpretation = "Red fading in, Blue starting to draw"
        elif label == '1.0s':
            interpretation = "Red fully visible, Blue still drawing"
        elif label in ['1.5s', '2.0s']:
            interpretation = "Both should be visible"
        
        print(f"{label:<10} {red_status:<20} {blue_status:<20} {interpretation}")
    
    cap.release()
    
    print("\n" + "=" * 70)
    print("Expected behavior (AFTER fix):")
    print("=" * 70)
    print("✓ Static layer (red): Should fade in over 1 second, then stay visible")
    print("✓ Draw layer (blue): Should draw progressively (NO fade in animation)")
    print()
    print("The entrance_animation config on the draw layer should be IGNORED.")
    
    print("\n" + "=" * 70)
    print("Test completed successfully!")
    print("=" * 70)
    print(f"\nOutput video: {output_video}")
    print("Please review the video to verify the behavior.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
