#!/usr/bin/env python3
"""
Test script for new animation and transition effects.
"""

import sys
import os
import numpy as np
import cv2

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from whiteboard_animator import apply_entrance_animation, generate_transition_frames

def test_entrance_animations():
    """Test new entrance animation types"""
    print("Testing entrance animations...")
    
    # Create a test frame (simple colored rectangle)
    frame = np.ones((1080, 1920, 3), dtype=np.uint8) * 255
    cv2.rectangle(frame, (760, 440), (1160, 640), (0, 0, 255), -1)  # Red rectangle
    
    test_cases = [
        ('pop', 0.5),
        ('appear', 0.5),
        ('reveal', 1.0),
        ('fadeblack', 1.0),
        ('fadewhite', 1.0),
        ('distance', 1.0),
        ('wipeleft', 1.0),
        ('wiperight', 1.0),
        ('wipeup', 1.0),
        ('wipedown', 1.0),
        ('slideleft', 1.0),
        ('slideright', 1.0),
        ('slideup', 1.0),
        ('slidedown', 1.0),
        ('smoothleft', 1.0),
        ('smoothright', 1.0),
        ('smoothup', 1.0),
        ('smoothdown', 1.0),
        ('circleopen', 1.0),
        ('circlecrop', 1.0),
        ('circleclose', 1.0),
        ('rectcrop', 1.0),
    ]
    
    results = []
    for anim_type, duration in test_cases:
        try:
            config = {
                'type': anim_type,
                'duration': duration
            }
            
            # Test at 50% progress (frame 15 of 30)
            result_frame = apply_entrance_animation(
                frame.copy(), 
                config, 
                frame_index=15,
                total_frames=30,
                frame_rate=30
            )
            
            # Check that we got a valid frame back
            if result_frame is not None and result_frame.shape == frame.shape:
                results.append((anim_type, "✅ PASS"))
            else:
                results.append((anim_type, "❌ FAIL - Invalid frame returned"))
        except Exception as e:
            results.append((anim_type, f"❌ FAIL - {str(e)}"))
    
    # Print results
    print("\nEntrance Animation Tests:")
    print("-" * 50)
    for anim_type, status in results:
        print(f"  {anim_type:20s} {status}")
    
    # Count passes
    passes = sum(1 for _, status in results if "✅" in status)
    total = len(results)
    print(f"\nTotal: {passes}/{total} tests passed")
    
    return passes == total


def test_scene_transitions():
    """Test new scene transition types"""
    print("\n\nTesting scene transitions...")
    
    # Create two test frames
    frame1 = np.ones((1080, 1920, 3), dtype=np.uint8) * 255
    cv2.rectangle(frame1, (760, 440), (1160, 640), (255, 0, 0), -1)  # Blue
    
    frame2 = np.ones((1080, 1920, 3), dtype=np.uint8) * 255
    cv2.rectangle(frame2, (760, 440), (1160, 640), (0, 255, 0), -1)  # Green
    
    test_cases = [
        'push_up',
        'push_top',
        'push_down',
        'push_bottom',
        'wipe_left',
        'wipeleft',
        'wipe_right',
        'wiperight',
        'wipe_up',
        'wipeup',
        'wipe_down',
        'wipedown',
        'fade_to_black',
        'fadeblack',
        'fade_to_white',
        'fadewhite',
        'pan',
        'camera_move',
        'zoom_out_in',
        'zoom',
        'reveal',
        'slide',
        'scene_slide',
    ]
    
    results = []
    for transition_type in test_cases:
        try:
            # Generate transition frames
            transition_frames = generate_transition_frames(
                frame1,
                frame2,
                transition_type,
                num_frames=15,
                fps=30
            )
            
            # Check that we got frames back
            if isinstance(transition_frames, list) and len(transition_frames) == 15:
                # Verify frames are valid
                all_valid = all(
                    isinstance(f, np.ndarray) and f.shape == frame1.shape 
                    for f in transition_frames
                )
                if all_valid:
                    results.append((transition_type, "✅ PASS"))
                else:
                    results.append((transition_type, "❌ FAIL - Invalid frames"))
            else:
                results.append((transition_type, f"❌ FAIL - Got {len(transition_frames) if isinstance(transition_frames, list) else 0} frames"))
        except Exception as e:
            results.append((transition_type, f"❌ FAIL - {str(e)}"))
    
    # Print results
    print("\nScene Transition Tests:")
    print("-" * 50)
    for transition_type, status in results:
        print(f"  {transition_type:20s} {status}")
    
    # Count passes
    passes = sum(1 for _, status in results if "✅" in status)
    total = len(results)
    print(f"\nTotal: {passes}/{total} tests passed")
    
    return passes == total


def main():
    print("=" * 60)
    print("Testing New Animation and Transition Effects")
    print("=" * 60)
    
    # Run tests
    entrance_pass = test_entrance_animations()
    transition_pass = test_scene_transitions()
    
    # Overall result
    print("\n" + "=" * 60)
    if entrance_pass and transition_pass:
        print("✅ ALL TESTS PASSED")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
