#!/usr/bin/env python3
"""
Test to verify that entrance animations happen BEFORE drawing animations,
not after them.
"""

import json
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw

# Create test images
def create_test_image(path, text, size=(400, 300), color=(0, 0, 0)):
    """Create a simple test image with text."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    draw.text((50, 100), text, fill=color)
    img.save(path)
    print(f"Created test image: {path}")

def main():
    # Create test directory
    test_dir = "/tmp/test_entrance_animation"
    os.makedirs(test_dir, exist_ok=True)
    
    # Create test images
    layer1_path = os.path.join(test_dir, "layer1.png")
    create_test_image(layer1_path, "Layer 1", color=(255, 0, 0))
    
    # Create a config with entrance animation
    config = {
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "skip_rate": 10,
                "layers": [
                    {
                        "image_path": layer1_path,
                        "position": {"x": 0, "y": 0},
                        "z_index": 1,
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
    print(f"Created test config: {config_path}")
    
    output_video = os.path.join(test_dir, "output.mp4")
    
    # Run the whiteboard animator
    print("\n" + "="*60)
    print("Running whiteboard animator...")
    print("="*60)
    
    cmd = f"cd /home/runner/work/whiteboard/whiteboard && python3 whiteboard_animator.py --config {config_path} --output {output_video} --width 640 --height 480 --fps 30"
    print(f"Command: {cmd}")
    
    ret = os.system(cmd)
    
    if ret != 0:
        print(f"❌ Whiteboard animator failed with return code: {ret}")
        return 1
    
    print("\n" + "="*60)
    print("Checking output video...")
    print("="*60)
    
    # Check if output video was created
    if not os.path.exists(output_video):
        print(f"❌ Output video not found: {output_video}")
        return 1
    
    # Analyze the video to check frame sequence
    cap = cv2.VideoCapture(output_video)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"✅ Output video created: {output_video}")
    print(f"   Total frames: {total_frames}")
    print(f"   FPS: {fps}")
    print(f"   Duration: {total_frames/fps:.2f}s")
    
    # Sample frames at different points
    frame_samples = [0, int(total_frames * 0.2), int(total_frames * 0.5), int(total_frames * 0.8), total_frames - 1]
    
    print("\n" + "="*60)
    print("Frame samples (checking for entrance animation):")
    print("="*60)
    
    for frame_idx in frame_samples:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if ret:
            # Calculate average brightness (to detect fade in)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray)
            
            # Check if frame has any red content (from our test layer)
            red_channel = frame[:, :, 2]  # BGR format
            red_content = np.mean(red_channel)
            
            print(f"Frame {frame_idx:4d} ({frame_idx/fps:.2f}s): brightness={avg_brightness:.1f}, red_content={red_content:.1f}")
    
    cap.release()
    
    print("\n" + "="*60)
    print("Test completed!")
    print("="*60)
    print("\nExpected behavior:")
    print("  1. First ~1 second: Entrance animation (fade in) - brightness should gradually increase")
    print("  2. After ~1 second: Drawing animation - content should be drawn progressively")
    print("\nCurrent (buggy) behavior:")
    print("  1. First few seconds: Drawing animation happens")
    print("  2. Then: Entrance animation is applied (which doesn't make sense)")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
