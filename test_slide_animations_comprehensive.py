#!/usr/bin/env python3
"""
Comprehensive test for all slide entrance animations.
Tests that slide animations (left, right, top, bottom, smooth variants, wipes) 
work correctly - elements start from outside camera and slide to position.
"""

import os
import sys
import json
import cv2
import numpy as np
import tempfile
import shutil

def create_test_image(output_path, width=1280, height=720):
    """Create a test image with a colored rectangle."""
    img = np.ones((height, width, 3), dtype=np.uint8) * 255
    # Create a distinctive colored rectangle (blue-ish)
    cv2.rectangle(img, (300, 150), (980, 570), (200, 100, 50), -1)
    cv2.putText(img, 'TEST', (500, 400), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 255), 5)
    cv2.imwrite(output_path, img)
    return img

def create_animation_config(test_dir, image_path, animation_type, duration=1.5):
    """Create a configuration for testing an entrance animation."""
    config = {
        "slides": [{
            "index": 0,
            "duration": 3,
            "layers": [{
                "image_path": image_path,
                "mode": "static",
                "z_index": 1,
                "entrance_animation": {
                    "type": animation_type,
                    "duration": duration
                }
            }]
        }]
    }
    config_path = os.path.join(test_dir, f"{animation_type}.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    return config_path

def verify_slide_animation(video_path, animation_type, expected_direction):
    """Verify that a slide animation works correctly."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return False, f"Could not open video: {video_path}"
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Check key frames
    results = []
    for frame_num in [0, 10, 20, 30, 40, 44, 60]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = cap.read()
        if not ret:
            continue
            
        # Detect colored pixels (the test rectangle is BGR: 200, 100, 50)
        colored_mask = (frame[:,:,0] >= 180) & (frame[:,:,0] <= 220) & \
                      (frame[:,:,1] >= 80) & (frame[:,:,1] <= 120) & \
                      (frame[:,:,2] >= 30) & (frame[:,:,2] <= 70)
        colored_ratio = colored_mask.sum() / (frame.shape[0] * frame.shape[1]) * 100
        results.append((frame_num, colored_ratio))
    
    cap.release()
    
    # Verify animation behavior
    # Frame 0 should have 0% or very little (element outside camera)
    # Frame 44+ should have significant portion (element slid in)
    if len(results) < 3:
        return False, f"Could not read enough frames"
    
    frame_0_visible = results[0][1]
    frame_44_visible = next((r[1] for r in results if r[0] >= 44), 0)
    
    # For slide animations, element should start from outside (0% visible)
    # and end up mostly visible (>10%)
    if frame_0_visible > 2:  # Allow small tolerance for compression
        return False, f"Frame 0 has {frame_0_visible:.1f}% visible (expected ~0%)"
    
    if frame_44_visible < 10:
        return False, f"Final frame has only {frame_44_visible:.1f}% visible (expected >10%)"
    
    # Check for gradual increase
    increasing = all(results[i][1] <= results[i+1][1] + 1 for i in range(len(results)-1))
    if not increasing:
        return False, f"Animation not smooth/increasing: {[r[1] for r in results]}"
    
    return True, f"Animation works correctly (0% → {frame_44_visible:.1f}%)"

def main():
    """Test all slide animations."""
    print("="*70)
    print("Testing Slide Entrance Animations")
    print("="*70)
    
    # Create temporary directory for test files
    test_dir = tempfile.mkdtemp(prefix="test_slide_anims_")
    print(f"\nTest directory: {test_dir}")
    
    try:
        # Create test image
        image_path = os.path.join(test_dir, "test_element.png")
        create_test_image(image_path)
        print(f"✓ Created test image: {image_path}")
        
        # Animations to test
        animations_to_test = [
            ('slide_in_left', 'left'),
            ('slide_in_right', 'right'),
            ('slide_in_top', 'top'),
            ('slide_in_bottom', 'bottom'),
            ('slideleft', 'left'),  # Alias
            ('slideright', 'right'),  # Alias
            ('slideup', 'bottom'),  # Alias
            ('slidedown', 'top'),  # Alias
            ('smoothleft', 'left'),
            ('smoothright', 'right'),
            ('smoothup', 'bottom'),
            ('smoothdown', 'top'),
        ]
        
        results = []
        for anim_type, direction in animations_to_test:
            print(f"\nTesting {anim_type}...")
            
            # Create config
            config_path = create_animation_config(test_dir, image_path, anim_type)
            
            # Generate video
            import subprocess
            cmd = [
                sys.executable,
                'whiteboard_animator.py',
                '--config', config_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            
            if result.returncode != 0:
                print(f"  ✗ Failed to generate video")
                print(f"    Error: {result.stderr[-200:]}")
                results.append((anim_type, False, "Video generation failed"))
                continue
            
            # Find generated video
            video_files = [f for f in os.listdir('save_videos') if anim_type in f and f.endswith('.mp4')]
            if not video_files:
                print(f"  ✗ No video file found")
                results.append((anim_type, False, "No video file"))
                continue
            
            video_path = os.path.join('save_videos', sorted(video_files)[-1])
            
            # Verify animation
            success, message = verify_slide_animation(video_path, anim_type, direction)
            results.append((anim_type, success, message))
            
            if success:
                print(f"  ✓ {message}")
            else:
                print(f"  ✗ {message}")
        
        # Summary
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        
        passed = sum(1 for _, success, _ in results if success)
        total = len(results)
        
        print(f"\nPassed: {passed}/{total}")
        
        if passed < total:
            print("\nFailed tests:")
            for anim_type, success, message in results:
                if not success:
                    print(f"  - {anim_type}: {message}")
        
        return passed == total
        
    finally:
        # Cleanup
        shutil.rmtree(test_dir, ignore_errors=True)
        print(f"\n✓ Cleaned up test directory")

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
