#!/usr/bin/env python3
"""
Test script for new animate.css style animations
Tests entrance and exit animations
"""

import os
import sys
import json
import cv2
import numpy as np

# Add whiteboard_modules to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from whiteboard_animator import apply_entrance_animation, apply_exit_animation

def create_test_frame(width=800, height=600):
    """Create a simple test frame with a colored rectangle."""
    frame = np.ones((height, width, 3), dtype=np.uint8) * 255
    # Draw a blue rectangle in the center
    cv2.rectangle(frame, (200, 150), (600, 450), (255, 100, 100), -1)
    # Add some text
    cv2.putText(frame, "TEST", (320, 320), cv2.FONT_HERSHEY_SIMPLEX, 
                2, (255, 255, 255), 3)
    return frame

def test_animation(anim_type, is_entrance=True, duration=1.0, fps=30):
    """Test a specific animation."""
    print(f"Testing {'entrance' if is_entrance else 'exit'} animation: {anim_type}")
    
    frame = create_test_frame()
    total_frames = int(duration * fps)
    
    animation_config = {
        'type': anim_type,
        'duration': duration
    }
    
    # Test at different progress points
    test_points = [0, total_frames // 4, total_frames // 2, total_frames - 1]
    
    for frame_idx in test_points:
        try:
            if is_entrance:
                result = apply_entrance_animation(
                    frame.copy(), animation_config, frame_idx, total_frames, fps
                )
            else:
                result = apply_exit_animation(
                    frame.copy(), animation_config, frame_idx, total_frames, fps
                )
            
            # Basic validation
            assert result is not None, f"Result is None at frame {frame_idx}"
            assert result.shape == frame.shape, f"Shape mismatch at frame {frame_idx}"
            
        except Exception as e:
            print(f"  ❌ FAILED at frame {frame_idx}: {str(e)}")
            return False
    
    print(f"  ✓ PASSED")
    return True

def main():
    """Run animation tests."""
    print("=" * 60)
    print("Testing New Animate.css Style Animations")
    print("=" * 60)
    print()
    
    # Test entrance animations
    entrance_animations = [
        # Attention seekers
        'bounce', 'flash', 'pulse', 'rubberBand', 'shakeX', 'shakeY',
        'headShake', 'swing', 'tada', 'wobble', 'jello', 'heartBeat',
        
        # Bounce variants
        'bounceInDown', 'bounceInUp', 'bounceInLeft', 'bounceInRight',
        
        # Fade variants
        'fadeIn', 'fadeInDown', 'fadeInDownBig', 'fadeInUp', 'fadeInUpBig',
        'fadeInLeft', 'fadeInLeftBig', 'fadeInRight', 'fadeInRightBig',
        'fadeInTopLeft', 'fadeInTopRight', 'fadeInBottomLeft', 'fadeInBottomRight',
        
        # Flip variants
        'flip', 'flipInX', 'flipInY',
        
        # LightSpeed variants
        'lightSpeedInRight', 'lightSpeedInLeft',
        
        # Rotate variants
        'rotateInDownLeft', 'rotateInDownRight', 'rotateInUpLeft', 'rotateInUpRight',
        
        # Special effects
        'hinge', 'jackInTheBox', 'rollIn',
        
        # Zoom variants
        'zoomInDown', 'zoomInUp', 'zoomInLeft', 'zoomInRight',
        
        # Slide variants
        'slideInUp',
    ]
    
    # Test exit animations
    exit_animations = [
        # Bounce exits
        'bounceOutDown', 'bounceOutUp', 'bounceOutLeft', 'bounceOutRight',
        
        # Fade exits
        'fadeOut', 'fadeOutDown', 'fadeOutDownBig', 'fadeOutUp', 'fadeOutUpBig',
        'fadeOutLeft', 'fadeOutLeftBig', 'fadeOutRight', 'fadeOutRightBig',
        'fadeOutTopLeft', 'fadeOutTopRight', 'fadeOutBottomLeft', 'fadeOutBottomRight',
        
        # Flip exits
        'flipOutX', 'flipOutY',
        
        # LightSpeed exits
        'lightSpeedOutRight', 'lightSpeedOutLeft',
        
        # Rotate exits
        'rotateOutDownLeft', 'rotateOutDownRight', 'rotateOutUpLeft', 'rotateOutUpRight',
        
        # Roll exit
        'rollOut',
        
        # Zoom exits
        'zoomOutDown', 'zoomOutUp', 'zoomOutLeft', 'zoomOutRight',
    ]
    
    print("ENTRANCE ANIMATIONS")
    print("-" * 60)
    entrance_passed = 0
    entrance_failed = 0
    
    for anim_type in entrance_animations:
        if test_animation(anim_type, is_entrance=True):
            entrance_passed += 1
        else:
            entrance_failed += 1
    
    print()
    print("EXIT ANIMATIONS")
    print("-" * 60)
    exit_passed = 0
    exit_failed = 0
    
    for anim_type in exit_animations:
        if test_animation(anim_type, is_entrance=False):
            exit_passed += 1
        else:
            exit_failed += 1
    
    print()
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Entrance Animations: {entrance_passed} passed, {entrance_failed} failed (total: {len(entrance_animations)})")
    print(f"Exit Animations: {exit_passed} passed, {exit_failed} failed (total: {len(exit_animations)})")
    print(f"Overall: {entrance_passed + exit_passed} passed, {entrance_failed + exit_failed} failed")
    print()
    
    if entrance_failed + exit_failed == 0:
        print("✓ ALL TESTS PASSED!")
        return 0
    else:
        print(f"❌ {entrance_failed + exit_failed} TESTS FAILED")
        return 1

if __name__ == '__main__':
    sys.exit(main())
