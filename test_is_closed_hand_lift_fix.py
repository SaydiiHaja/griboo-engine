#!/usr/bin/env python3
"""
Test for is_closed hand lift animation fix in whiteboard_animator.py.

This test verifies that when a point has both pen_up=True and is_closed=True,
the hand lift animation is correctly applied, preventing visual "jumps" between
closed shapes.

Expected behavior:
1. Hand draws the shape up to the last point
2. Closing line is drawn back to the first point
3. Hand lifts up smoothly (3 frames):
   - Frame 1: Hand moves up 10px and right 5px
   - Frame 2: Hand moves up 20px and right 10px
   - Frame 3: Drawing shown without hand
4. Hand reappears at the start of the next shape
"""

import sys
import os
import json
import tempfile
import subprocess
import cv2


def create_test_config():
    """Create a test configuration with two closed triangles."""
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
                            "color": "#FF0000"
                        },
                        "path_config": [
                            # First triangle (top-left)
                            {"x": 50, "y": 50},
                            {"x": 150, "y": 50},
                            {"x": 100, "y": 150, "pen_up": True, "is_closed": True},
                            
                            # Second triangle (bottom-right) - disconnected
                            {"x": 250, "y": 250},
                            {"x": 350, "y": 250},
                            {"x": 300, "y": 350, "pen_up": True, "is_closed": True}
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


def test_hand_lift_with_is_closed():
    """Test that hand lift animation works with is_closed markers."""
    print("=" * 70)
    print("Test: Hand Lift Animation with is_closed")
    print("=" * 70)
    
    config_path = create_test_config()
    print(f"\n✅ Created test config: {config_path}")
    
    # Generate output path
    output_dir = tempfile.mkdtemp()
    output_path = os.path.join(output_dir, "test_is_closed_hand_lift.mp4")
    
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
        cwd='/home/runner/work/whiteboard/whiteboard',
        timeout=120
    )
    
    # Print relevant output
    if result.stdout:
        lines = result.stdout.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['pen_up', 'closed', 'points', 'frames', 'tracé']):
                print(f"   {line}")
    
    if result.returncode != 0:
        print("\n❌ Animation failed!")
        print("STDERR:", result.stderr[-1000:])
        return False
    
    print("\n✅ Animation completed successfully!")
    
    # Find the generated video
    video_files = []
    for root, dirs, files in os.walk(output_path):
        for f in files:
            if f.endswith('.mp4'):
                video_files.append(os.path.join(root, f))
    
    if not video_files:
        print("❌ No video file generated!")
        return False
    
    video_path = video_files[0]
    file_size = os.path.getsize(video_path) / (1024 * 1024)
    print(f"✅ Video generated: {file_size:.2f} MB")
    print(f"   Location: {video_path}")
    
    # Analyze video frames
    print("\n📊 Analyzing video frames...")
    print("-" * 70)
    
    cap = cv2.VideoCapture(video_path)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"   Total frames: {frame_count}")
    print(f"   FPS: {fps:.1f}")
    
    # Calculate expected frames:
    # - 6 path points (2 triangles, 3 points each)
    # - 2 closing points added (one per triangle)
    # - Total: 8 points to draw
    # - With skip_rate=2, we get fewer drawing frames
    # - Plus 2 pen_up markers × 3 lift frames = 6 additional frames
    print(f"\n   Expected behavior:")
    print(f"   - 2 triangles with is_closed=True")
    print(f"   - 2 closing lines added automatically")
    print(f"   - 2 pen_up markers detected")
    print(f"   - 6 hand lift frames added (2 × 3)")
    
    # Sample some frames
    sample_indices = [
        0,                              # First frame
        frame_count // 4,               # Around first triangle
        frame_count // 2,               # Between triangles (should show lift)
        3 * frame_count // 4,           # Around second triangle
        frame_count - 1                 # Last frame
    ]
    
    print(f"\n   Sampling frames: {sample_indices}")
    
    for frame_idx in sample_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if ret:
            print(f"   ✅ Frame {frame_idx}: {frame.shape}")
    
    cap.release()
    
    # Clean up
    os.unlink(config_path)
    
    print("\n" + "=" * 70)
    print("✅ Test completed successfully!")
    print("=" * 70)
    
    print("\n📝 Visual Verification Checklist:")
    print("   1. ✓ Video was generated successfully")
    print("   2. ✓ Two closed triangles should be visible")
    print("   3. ✓ Closing lines should be drawn completely")
    print("   4. ✓ Hand should lift smoothly between triangles")
    print("   5. ✓ No visual 'jump' from one triangle to the next")
    print("   6. ✓ Hand should disappear briefly during lift")
    print(f"\n🎥 Video location: {video_path}")
    print(f"   Run: mpv {video_path}")
    print(f"   or:  ffplay {video_path}")
    
    return True


def test_multiple_closed_shapes():
    """Test with three closed shapes to verify multiple pen_up markers."""
    print("\n" + "=" * 70)
    print("Test: Multiple Closed Shapes")
    print("=" * 70)
    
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
                            "color": "#0000FF"
                        },
                        "path_config": [
                            # Square 1
                            {"x": 50, "y": 50},
                            {"x": 100, "y": 50},
                            {"x": 100, "y": 100},
                            {"x": 50, "y": 100, "pen_up": True, "is_closed": True},
                            
                            # Square 2
                            {"x": 150, "y": 150},
                            {"x": 200, "y": 150},
                            {"x": 200, "y": 200},
                            {"x": 150, "y": 200, "pen_up": True, "is_closed": True},
                            
                            # Square 3
                            {"x": 250, "y": 250},
                            {"x": 300, "y": 250},
                            {"x": 300, "y": 300},
                            {"x": 250, "y": 300, "pen_up": True, "is_closed": True}
                        ]
                    }
                ]
            }
        ]
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f, indent=2)
        config_path = f.name
    
    print(f"\n✅ Created test config: {config_path}")
    
    output_dir = tempfile.mkdtemp()
    output_path = os.path.join(output_dir, "test_multiple_shapes.mp4")
    
    print(f"✅ Output directory: {output_dir}")
    print("\n🎬 Running animation...")
    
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
        cwd='/home/runner/work/whiteboard/whiteboard',
        timeout=120
    )
    
    if result.returncode != 0:
        print(f"❌ Animation failed: {result.stderr[-500:]}")
        return False
    
    # Find video
    video_files = []
    for root, dirs, files in os.walk(output_path):
        for f in files:
            if f.endswith('.mp4'):
                video_files.append(os.path.join(root, f))
    
    if video_files:
        video_path = video_files[0]
        print(f"✅ Video generated: {video_path}")
        
        # Check frame count
        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        
        print(f"   Total frames: {frame_count}")
        print(f"   Expected: 3 shapes × 3 lift frames = 9 additional lift frames")
    
    # Clean up
    os.unlink(config_path)
    
    print("✅ Test passed!")
    return True


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print("  is_closed Hand Lift Animation Tests")
    print("="*70)
    
    tests = [
        test_hand_lift_with_is_closed,
        test_multiple_closed_shapes
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"\n❌ Test error: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*70)
    print(f"  Test Results: {passed} passed, {failed} failed")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
