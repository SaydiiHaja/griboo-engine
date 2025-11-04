#!/usr/bin/env python3
"""
Test script to verify pen_up markers don't leave traces on final image.

This test creates a simple SVG with multiple paths (pen lifts) and verifies
that the final rendered image only contains the actual drawn paths, not
phantom lines between disconnected segments.
"""

import os
import sys
import json
import tempfile
import subprocess
import cv2
import numpy as np

# Create a test SVG with multiple disconnected paths (pen ups)
test_svg = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
  <!-- First path: horizontal line at top -->
  <path d="M 50,50 L 150,50" stroke="black" stroke-width="5" fill="none"/>
  
  <!-- Second path: horizontal line at bottom (disconnected - pen up) -->
  <path d="M 50,150 L 150,150" stroke="black" stroke-width="5" fill="none"/>
  
  <!-- Third path: vertical line on right (disconnected - pen up) -->
  <path d="M 250,50 L 250,150" stroke="black" stroke-width="5" fill="none"/>
</svg>
"""

def create_test_config():
    """Create a test configuration for the whiteboard animator."""
    # Create temporary SVG file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(test_svg)
        svg_path = f.name
    
    config = {
        "slides": [
            {
                "index": 0,
                "skip_rate": 5,
                "duration": 3,
                "layers": [
                    {
                        "type": "shape",
                        "z_index": 0,
                        "mode": "draw",
                        "skip_rate": 2,
                        "svg_path": svg_path,
                        "svg_sampling_rate": 3,
                        "width": 400,
                        "height": 400,
                        "shape_config": {
                            "color": "#000000",
                            "stroke_width": 5
                        },
                        "position": {
                            "x": 0,
                            "y": 0
                        }
                    }
                ]
            }
        ]
    }
    
    # Create temporary config file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f, indent=2)
        config_path = f.name
    
    return config_path, svg_path


def verify_no_phantom_lines(video_path):
    """
    Verify that the final frame doesn't contain phantom lines between disconnected paths.
    
    This checks that there are no lines connecting the three separate segments:
    - Top horizontal line (50,50) to (150,50)
    - Bottom horizontal line (50,150) to (150,150)
    - Right vertical line (250,50) to (250,150)
    
    Phantom lines would appear:
    - From (150,50) to (50,150) - connecting top to bottom line
    - From (150,150) to (250,50) - connecting bottom to right line
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Failed to open video: {video_path}")
        return False
    
    # Read last frame
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_count - 1)
    ret, frame = cap.read()
    cap.release()
    
    if not ret or frame is None:
        print("❌ Failed to read final frame")
        return False
    
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Check for phantom lines by sampling points that should be white (not drawn)
    # These points are in the middle of where phantom lines would appear
    
    # Point between top line and bottom line (vertical gap)
    phantom_check_1 = gray[100, 100]  # Should be white (255)
    
    # Point between bottom line and right vertical line (diagonal gap)
    phantom_check_2 = gray[100, 200]  # Should be white (255)
    
    # Points on actual drawn lines (should be black/dark)
    actual_line_1 = gray[50, 100]   # Top horizontal line
    actual_line_2 = gray[150, 100]  # Bottom horizontal line
    actual_line_3 = gray[100, 250]  # Right vertical line
    
    print(f"  Phantom check 1 (should be ~255): {phantom_check_1}")
    print(f"  Phantom check 2 (should be ~255): {phantom_check_2}")
    print(f"  Actual line 1 (should be <128): {actual_line_1}")
    print(f"  Actual line 2 (should be <128): {actual_line_2}")
    print(f"  Actual line 3 (should be <128): {actual_line_3}")
    
    # Verify phantom regions are white (within tolerance)
    phantom_threshold = 240  # Allow some compression artifacts
    if phantom_check_1 < phantom_threshold or phantom_check_2 < phantom_threshold:
        print(f"❌ FAIL: Phantom lines detected!")
        print(f"   Expected white (>{phantom_threshold}) in gap regions")
        return False
    
    # Verify actual lines are dark
    line_threshold = 128
    if actual_line_1 > line_threshold or actual_line_2 > line_threshold or actual_line_3 > line_threshold:
        print(f"❌ FAIL: Actual lines not visible!")
        print(f"   Expected dark (<{line_threshold}) on drawn lines")
        return False
    
    print("✅ PASS: No phantom lines detected, actual lines present")
    return True


def main():
    print("="*60)
    print("Testing pen_up fix: No phantom lines between disconnected paths")
    print("="*60)
    
    # Create test config
    print("\n1. Creating test configuration...")
    config_path, svg_path = create_test_config()
    print(f"   Config: {config_path}")
    print(f"   SVG: {svg_path}")
    
    # Run whiteboard animator
    print("\n2. Running whiteboard animator...")
    cmd = ["python3", "whiteboard_animator.py", "--config", config_path]
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode != 0:
        print(f"❌ Whiteboard animator failed with code {result.returncode}")
        # Cleanup
        os.unlink(config_path)
        os.unlink(svg_path)
        return 1
    
    # Find generated video
    print("\n3. Verifying output...")
    save_videos_dir = "save_videos"
    if not os.path.exists(save_videos_dir):
        print(f"❌ Output directory not found: {save_videos_dir}")
        os.unlink(config_path)
        os.unlink(svg_path)
        return 1
    
    # Get most recent video
    videos = [f for f in os.listdir(save_videos_dir) if f.endswith('.mp4')]
    if not videos:
        print(f"❌ No videos found in {save_videos_dir}")
        os.unlink(config_path)
        os.unlink(svg_path)
        return 1
    
    videos.sort(key=lambda x: os.path.getmtime(os.path.join(save_videos_dir, x)))
    latest_video = os.path.join(save_videos_dir, videos[-1])
    print(f"   Checking: {latest_video}")
    
    # Verify no phantom lines
    success = verify_no_phantom_lines(latest_video)
    
    # Cleanup
    print("\n4. Cleanup...")
    os.unlink(config_path)
    os.unlink(svg_path)
    
    if success:
        print("\n" + "="*60)
        print("✅ TEST PASSED: Pen up fix working correctly!")
        print("="*60)
        return 0
    else:
        print("\n" + "="*60)
        print("❌ TEST FAILED: Phantom lines still present")
        print("="*60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
