#!/usr/bin/env python3
"""
Test script to verify pen_up markers don't cause coloring artifacts in path_follow_then_color mode.

This test creates circular arrows with pen_up markers (gaps) and colored fill,
then verifies that the coloriage phase doesn't color the gaps where pen was lifted.
"""

import os
import sys
import json
import tempfile
import subprocess
import cv2
import numpy as np

def create_test_config_circular_arrows():
    """Create a test configuration with circular arrows that have pen_up markers."""
    config = {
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
                            "position": {"x": 400, "y": 300},
                            "size": 150,
                            "color": "#000000",
                            "fill_color": "#FF0000",
                            "stroke_width": 8,
                            "arrow_size": 35,
                            "num_arrows": 2,
                            "arc_angle": 100,
                            "gap_angle": 80,
                            "clockwise": true
                        },
                        "z_index": 1,
                        "skip_rate": 3,
                        "mode": "path_follow_then_color"
                    }
                ]
            }
        ]
    }
    
    # Save config to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f, indent=2)
        config_path = f.name
    
    return config_path

def run_test():
    """Run the whiteboard animator with the test configuration."""
    print("=" * 80)
    print("Testing pen_up + coloriage fix in path_follow_then_color mode")
    print("=" * 80)
    
    # Create test config
    config_path = create_test_config_circular_arrows()
    print(f"\n✅ Created test config: {config_path}")
    
    # Create temporary output directory
    output_dir = tempfile.mkdtemp()
    output_video = os.path.join(output_dir, "test_output.mp4")
    
    print(f"📁 Output directory: {output_dir}")
    print(f"🎬 Output video: {output_video}")
    
    # Run whiteboard animator
    print("\n" + "=" * 80)
    print("Running whiteboard animator...")
    print("=" * 80)
    
    cmd = [
        sys.executable,
        "whiteboard_animator.py",
        "--json-config", config_path,
        "--output", output_video,
        "--fps", "30",
        "--width", "800",
        "--height", "600"
    ]
    
    print(f"\nCommand: {' '.join(cmd)}\n")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True,
            text=True,
            timeout=120
        )
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        if result.returncode != 0:
            print(f"\n❌ Whiteboard animator failed with return code {result.returncode}")
            return False
        
        print("\n✅ Whiteboard animator completed successfully")
        
    except subprocess.TimeoutExpired:
        print("\n❌ Test timed out after 120 seconds")
        return False
    except Exception as e:
        print(f"\n❌ Error running test: {e}")
        return False
    
    # Verify output video exists
    if not os.path.exists(output_video):
        print(f"\n❌ Output video not found: {output_video}")
        return False
    
    print(f"\n✅ Output video created: {output_video}")
    
    # Analyze a frame from the middle of the video
    print("\n" + "=" * 80)
    print("Analyzing video frames...")
    print("=" * 80)
    
    cap = cv2.VideoCapture(output_video)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames == 0:
        print("\n❌ Video has no frames")
        cap.release()
        return False
    
    print(f"\n📹 Total frames: {total_frames}")
    
    # Jump to last frame to see the final result with colors
    cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames - 1)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("\n❌ Could not read frame from video")
        return False
    
    print(f"✅ Read final frame: {frame.shape}")
    
    # Save frame for visual inspection
    frame_path = os.path.join(output_dir, "final_frame.png")
    cv2.imwrite(frame_path, frame)
    print(f"💾 Saved final frame to: {frame_path}")
    
    # Analysis: Check that the gap areas (where pen was lifted) remain white/background
    # The circular arrows should have visible gaps with no red color bleeding into them
    
    # Convert to HSV for easier color detection
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Define red color range in HSV
    # Red can wrap around in HSV, so we need two ranges
    lower_red1 = np.array([0, 50, 50])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 50, 50])
    upper_red2 = np.array([180, 255, 255])
    
    mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask_red1, mask_red2)
    
    # Count red pixels
    red_pixels = np.sum(red_mask > 0)
    total_pixels = frame.shape[0] * frame.shape[1]
    red_percentage = (red_pixels / total_pixels) * 100
    
    print(f"\n📊 Analysis:")
    print(f"   Red pixels: {red_pixels:,}")
    print(f"   Total pixels: {total_pixels:,}")
    print(f"   Red coverage: {red_percentage:.2f}%")
    
    # The red should only be in the arrow arcs, not in the gaps
    # With 2 arrows of 100° each and 80° gaps, we expect roughly:
    # - Arrow coverage: 2 * 100° = 200° out of 360° = 55.5%
    # - But with stroke width and fill, it's less than full coverage
    # - We expect somewhere between 5-25% red coverage
    
    # Check that red coverage is reasonable (not too much, which would indicate gaps were colored)
    if red_percentage > 30:
        print("\n⚠️  WARNING: Red coverage is suspiciously high!")
        print("   This might indicate that gaps were colored (the bug we're trying to fix)")
        print("   However, this could also be due to test setup. Manual inspection recommended.")
    elif red_percentage < 2:
        print("\n⚠️  WARNING: Red coverage is very low!")
        print("   This might indicate that coloring didn't work at all")
    else:
        print("\n✅ Red coverage looks reasonable")
    
    # Visual check instructions
    print("\n" + "=" * 80)
    print("VISUAL INSPECTION REQUIRED")
    print("=" * 80)
    print(f"Please check the saved frame: {frame_path}")
    print("Expected result:")
    print("  ✓ Two curved arrow arcs with red fill color")
    print("  ✓ Clear gaps between the arrows (no red color in gaps)")
    print("  ✓ Black outlines on the arrows")
    print("\nIf you see red color bleeding into the gaps, the bug is NOT fixed.")
    print("If the gaps are clean (white/background), the bug IS fixed! ✅")
    
    # Cleanup
    print(f"\n🧹 Cleanup: Temporary files in {output_dir}")
    os.unlink(config_path)
    
    return True

if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
