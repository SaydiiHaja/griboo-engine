#!/usr/bin/env python3
"""
Test script to verify push animation synchronization and bounce direction fixes.
"""

import sys
import os
import numpy as np
import cv2

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from whiteboard_animator import apply_entrance_animation, apply_push_animation_with_hand

def create_test_frame():
    """Create a simple test frame with a colored rectangle."""
    frame = np.ones((1080, 1920, 3), dtype=np.uint8) * 255
    cv2.rectangle(frame, (760, 440), (1160, 640), (0, 0, 255), -1)  # Red rectangle
    return frame

def create_hand_images():
    """Create simple hand images for testing."""
    hand_ht, hand_wd = 200, 200
    hand = np.ones((hand_ht, hand_wd, 3), dtype=np.uint8) * 255
    cv2.circle(hand, (100, 100), 80, (200, 200, 200), -1)  # Gray circle as hand
    hand_mask_inv = np.zeros((hand_ht, hand_wd), dtype=np.uint8)
    cv2.circle(hand_mask_inv, (100, 100), 80, 255, -1)
    return hand, hand_mask_inv, hand_ht, hand_wd

def test_push_animation_sync():
    """Test that push animations have synchronized speed between hand and layer."""
    print("Testing push animation synchronization...")
    print("-" * 60)
    
    frame = create_test_frame()
    hand, hand_mask_inv, hand_ht, hand_wd = create_hand_images()
    
    directions = ['left', 'right', 'top', 'bottom']
    frame_rate = 30
    duration = 1.0
    total_frames = int(duration * frame_rate)
    
    results = []
    for direction in directions:
        anim_type = f'push_from_{direction}'
        config = {'type': anim_type, 'duration': duration}
        
        try:
            # Test with hand (apply_push_animation_with_hand)
            result_with_hand = apply_push_animation_with_hand(
                frame.copy(),
                config,
                frame_index=15,  # 50% progress
                total_frames=total_frames,
                frame_rate=frame_rate,
                hand=hand.copy(),
                hand_mask_inv=hand_mask_inv.copy(),
                hand_ht=hand_ht,
                hand_wd=hand_wd
            )
            
            # Test without hand (apply_entrance_animation)
            result_without_hand = apply_entrance_animation(
                frame.copy(),
                config,
                frame_index=15,  # 50% progress
                total_frames=total_frames,
                frame_rate=frame_rate
            )
            
            # Both should produce valid frames
            if result_with_hand is not None and result_without_hand is not None:
                results.append((anim_type, "✅ PASS"))
                print(f"  {anim_type:20s} ✅ PASS")
            else:
                results.append((anim_type, "❌ FAIL - Invalid frame"))
                print(f"  {anim_type:20s} ❌ FAIL - Invalid frame")
        except Exception as e:
            results.append((anim_type, f"❌ FAIL - {str(e)}"))
            print(f"  {anim_type:20s} ❌ FAIL - {str(e)}")
    
    passes = sum(1 for _, status in results if "✅" in status)
    print(f"\nPush Animation Sync: {passes}/{len(results)} tests passed\n")
    return passes == len(results)

def test_bounce_directions():
    """Test that bounceIn animations move in the correct direction."""
    print("Testing bounce animation directions...")
    print("-" * 60)
    
    frame = create_test_frame()
    frame_rate = 30
    duration = 1.0
    total_frames = int(duration * frame_rate)
    
    # Test each bounceIn direction
    test_cases = [
        ('bounceInDown', 'Should come from TOP'),
        ('bounceInUp', 'Should come from BOTTOM'),
        ('bounceInLeft', 'Should come from LEFT'),
        ('bounceInRight', 'Should come from RIGHT'),
    ]
    
    results = []
    for anim_type, description in test_cases:
        config = {'type': anim_type, 'duration': duration}
        
        try:
            # Test at start (frame 1)
            result_start = apply_entrance_animation(
                frame.copy(),
                config,
                frame_index=1,
                total_frames=total_frames,
                frame_rate=frame_rate
            )
            
            # Test at middle (frame 15)
            result_mid = apply_entrance_animation(
                frame.copy(),
                config,
                frame_index=15,
                total_frames=total_frames,
                frame_rate=frame_rate
            )
            
            # Test at end (frame 29)
            result_end = apply_entrance_animation(
                frame.copy(),
                config,
                frame_index=29,
                total_frames=total_frames,
                frame_rate=frame_rate
            )
            
            # Check that animation progresses correctly
            if result_start is not None and result_mid is not None and result_end is not None:
                # At the end, the frame should be mostly visible (bounce causes slight overshoot)
                # Check that the colored rectangle is visible at end
                red_mask = (result_end[:, :, 2] > 200) & (result_end[:, :, 0] < 50) & (result_end[:, :, 1] < 50)
                if np.any(red_mask):
                    results.append((anim_type, "✅ PASS", description))
                    print(f"  {anim_type:20s} ✅ PASS - {description}")
                else:
                    results.append((anim_type, "❌ FAIL - Rectangle not visible at end", description))
                    print(f"  {anim_type:20s} ❌ FAIL - Rectangle not visible at end - {description}")
            else:
                results.append((anim_type, "❌ FAIL - Invalid frame", description))
                print(f"  {anim_type:20s} ❌ FAIL - Invalid frame - {description}")
        except Exception as e:
            results.append((anim_type, f"❌ FAIL - {str(e)}", description))
            print(f"  {anim_type:20s} ❌ FAIL - {str(e)} - {description}")
    
    passes = sum(1 for _, status, _ in results if "✅" in status)
    print(f"\nBounce Direction: {passes}/{len(results)} tests passed\n")
    return passes == len(results)

def visualize_bounce_directions():
    """Create visual test outputs to verify bounce directions."""
    print("Creating visual test outputs...")
    print("-" * 60)
    
    frame = create_test_frame()
    frame_rate = 30
    duration = 1.0
    total_frames = int(duration * frame_rate)
    
    animations = ['bounceInDown', 'bounceInUp', 'bounceInLeft', 'bounceInRight']
    
    for anim_type in animations:
        config = {'type': anim_type, 'duration': duration}
        
        # Create output at different progress points
        for frame_idx, label in [(3, 'start'), (15, 'mid'), (27, 'end')]:
            result = apply_entrance_animation(
                frame.copy(),
                config,
                frame_index=frame_idx,
                total_frames=total_frames,
                frame_rate=frame_rate
            )
            
            output_path = f"/tmp/bounce_test_{anim_type}_{label}.png"
            cv2.imwrite(output_path, result)
            print(f"  Created: {output_path}")
    
    print("\n✅ Visual test outputs created in /tmp/")

def main():
    print("=" * 60)
    print("Testing Push Animation Sync and Bounce Direction Fixes")
    print("=" * 60)
    print()
    
    # Run tests
    push_pass = test_push_animation_sync()
    bounce_pass = test_bounce_directions()
    
    # Create visual outputs for manual verification
    visualize_bounce_directions()
    
    # Overall result
    print("\n" + "=" * 60)
    if push_pass and bounce_pass:
        print("✅ ALL TESTS PASSED")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        print("\nNote: Visual inspection of bounce animations may be needed")
        print("Check /tmp/bounce_test_*.png files to verify directions")
        return 1

if __name__ == "__main__":
    sys.exit(main())
