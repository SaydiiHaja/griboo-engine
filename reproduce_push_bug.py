
import numpy as np
import importlib.util
import sys
import os

# Import griboo-engine.py
spec = importlib.util.spec_from_file_location("griboo_engine", "/home/armel/dev/griboo/griboo-engine/griboo-engine.py")
griboo_engine = importlib.util.module_from_spec(spec)
sys.modules["griboo_engine"] = griboo_engine
spec.loader.exec_module(griboo_engine)

from griboo_engine import apply_push_animation_with_hand

def test_logic():
    # Create a dummy frame (3-channel BGR)
    h, w = 10, 10
    frame = np.zeros((h, w, 3), dtype=np.uint8)
    # Fill with some values to track movement
    for i in range(w):
        frame[:, i] = [i+1, i+1, i+1]
    
    print(f"Original Frame (channel 0): {frame[0, :, 0]}")
    
    # Mock hand
    hand = np.zeros((1, 1, 3), dtype=np.uint8)
    hand_mask = np.ones((1, 1), dtype=np.float32)
    
    # Test Push From Left (Should move Right)
    # Expectation at 50%: [3, 4, 0, 0] or [0, 0, 1, 2] depending on if it pushes IN or OUT.
    # "Push elements ONTO the scene".
    # So it enters.
    # If enters from left, it moves Right.
    # At 50%, it should be half in.
    # [3, 4, ?, ?] -> Right part of image is visible on Left side of screen?
    # If image is `[1 2 3 4]`.
    # And it slides in from Left.
    # We see `[?, ?, 1, 2]`? No, that's entering from Right.
    # If it enters from Left, the Leading edge is the Right edge (4).
    # So we see `[?, ?, 3, 4]`? No.
    # If I push a paper from left to right.
    # The Right edge of the paper enters first.
    # So we see `[4]`, then `[3, 4]`, then `[2, 3, 4]`, then `[1, 2, 3, 4]`.
    # So at 50%, we see `[3, 4]` at `[0, 1]`.
    # Dest `[:2]`. Source `[2:]`.
    
    # Create dummy hand
    hand_wd, hand_ht = 50, 50
    hand = np.zeros((hand_ht, hand_wd, 3), dtype=np.uint8)
    hand_mask_inv = np.ones((hand_ht, hand_wd), dtype=np.uint8)

    print("\n--- Push From Left (Expectation: Move Right) ---")
    config = {'type': 'push_from_left', 'duration': 1.0}
    # Test with start of animation (negative coordinates for hand)
    print("Testing start of animation (negative hand coordinates)...")
    res_start = apply_push_animation_with_hand(frame, config, 0, 10, 10, hand, hand_mask_inv, hand_ht, hand_wd)
    print("Result at 0% (Hand drawing should not crash): Success")

    # 50% progress
    res = apply_push_animation_with_hand(frame, config, 5, 10, 10, hand, hand_mask_inv, hand_ht, hand_wd)
    print("Result at 50%:", res[0, :, 0])
    
    print("\n--- Push From Right (Expectation: Move Left) ---")
    config = {'type': 'push_from_right', 'duration': 1.0}
    # 50% progress
    # If enters from Right. Moves Left.
    # Leading edge is Left edge (1).
    # We see `[1]`, then `[1, 2]`.
    # At 50%, we see `[1, 2]` at `[2, 3]`.
    # Dest `[2:]`. Source `[:2]`.
    res = apply_push_animation_with_hand(frame, config, 5, 10, 10, hand, hand_mask_inv, hand_ht, hand_wd)
    print("Result at 50%:", res[0, :, 0])

    print("\n--- Push From Left with Ease In Out ---")
    config_eio = {'type': 'push_from_left', 'duration': 1.0, 'easing': 'ease_in_out'}
    res_eio = apply_push_animation_with_hand(frame, config_eio, 5, 10, 10, hand, hand_mask_inv, hand_ht, hand_wd)
    print("Result at 50% (Ease In Out):", res_eio[0, :, 0])

if __name__ == "__main__":
    test_logic()
