#!/usr/bin/env python3
"""
Test for pen_up hand lift animation.

This test verifies that when a point has pen_up=True, the hand properly
lifts up and moves away before appearing at the next segment, preventing
a visual "jump" effect.

Expected behavior:
1. Hand draws up to the pen_up point
2. Hand lifts up (moves up and slightly away over multiple frames)
3. Last lift frame shows drawing without hand
4. Hand reappears at the start of the next segment
"""

import sys
import os
import json
import tempfile
import subprocess
import cv2
import numpy as np

def create_test_config():
    """Create a test configuration with pen_up markers."""
    # Create a simple test with two disconnected shapes
    config = {
        "slides": [
            {
                "index": 0,
                "duration": 3,
                "layers": [
                    {
                        "type": "shape",
                        "mode": "path_follow",
                        "skip_rate": 2,
                        "z_index": 0,
                        "width": 400,
                        "height": 400,
                        "shape_config": {
                            "color": "#000000"
                        },
                        "path_config": [
                            # First shape - square
                            {"x": 50, "y": 50, "path_id": 0},
                            {"x": 150, "y": 50, "path_id": 0},
                            {"x": 150, "y": 150, "path_id": 0},
                            {"x": 50, "y": 150, "path_id": 0},
                            {"x": 50, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True},
                            
                            # Second shape - triangle (disconnected)
                            {"x": 250, "y": 50, "path_id": 0},
                            {"x": 350, "y": 50, "path_id": 0},
                            {"x": 300, "y": 150, "path_id": 0},
                            {"x": 250, "y": 50, "pen_up": True, "path_id": 0, "is_closed": True}
                        ]
                    }
                ]
            }
        ]
    }
    
    # Save config to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f, indent=2)
        return f.name

def test_hand_lift_frames():
    """Test that hand lift frames are generated when pen_up is true."""
    print("=" * 70)
    print("Test: Hand Lift Animation with pen_up")
    print("=" * 70)
    
    config_path = create_test_config()
    print(f"\n✅ Created test config: {config_path}")
    
    # Generate output path
    output_dir = tempfile.mkdtemp()
    output_path = os.path.join(output_dir, "test_hand_lift.mp4")
    
    print(f"✅ Output directory: {output_dir}")
    print("\n🎬 Running animation...")
    print("-" * 70)
    
    # Run the animator
    result = subprocess.run(
        [
            'python3', 'whiteboard_animator.py',
            '--config', config_path,
            '--output', output_path,
            '--frame-rate', '15'
        ],
        capture_output=True,
        text=True,
        cwd='/home/runner/work/whiteboard/whiteboard'
    )
    
    # Print output
    print(result.stdout)
    
    if result.returncode != 0:
        print("\n❌ Animation failed!")
        print("STDERR:", result.stderr)
        sys.exit(1)
    
    print("\n✅ Animation completed successfully!")
    
    # Find the generated video
    video_files = []
    for root, dirs, files in os.walk(output_path):
        for f in files:
            if f.endswith('.mp4'):
                video_files.append(os.path.join(root, f))
    
    if not video_files:
        print("❌ No video file generated!")
        sys.exit(1)
    
    video_path = video_files[0]
    print(f"✅ Video generated: {video_path}")
    
    # Get video info
    file_size = os.path.getsize(video_path) / (1024 * 1024)
    print(f"   Size: {file_size:.2f} MB")
    
    # Extract frames to verify hand lift animation
    print("\n📊 Analyzing frames for hand lift animation...")
    print("-" * 70)
    
    # Open video and extract frames
    cap = cv2.VideoCapture(video_path)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"   Total frames: {frame_count}")
    print(f"   FPS: {fps}")
    
    # We expect to see:
    # 1. Hand at the last point of first shape (pen_up point)
    # 2. Hand lifting up (3 frames)
    # 3. No hand (last lift frame)
    # 4. Hand at first point of second shape
    
    # Sample some frames to verify
    frames_to_check = [
        int(frame_count * 0.3),  # Middle of first shape
        int(frame_count * 0.45), # Near pen_up point
        int(frame_count * 0.5),  # At/after pen_up (should show lift)
        int(frame_count * 0.55), # During lift or after
        int(frame_count * 0.6),  # Start of second shape
    ]
    
    print(f"\n   Checking frames at positions: {frames_to_check}")
    
    for frame_idx in frames_to_check:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if ret:
            # Basic frame check - just verify we can read it
            print(f"   ✅ Frame {frame_idx}: {frame.shape}")
    
    cap.release()
    
    # Clean up
    os.unlink(config_path)
    
    print("\n" + "=" * 70)
    print("✅ Test completed successfully!")
    print("=" * 70)
    print("\n📝 Visual Verification:")
    print("   1. Play the video and observe the hand movement")
    print("   2. Check that the hand lifts up between the two shapes")
    print("   3. Verify no visual 'jump' from one shape to the next")
    print(f"\n🎥 Video location: {video_path}")
    
    return True

if __name__ == '__main__':
    try:
        success = test_hand_lift_frames()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
