
import numpy as np
import importlib.util
import sys

# Import griboo-engine.py
spec = importlib.util.spec_from_file_location("griboo_engine", "/home/armel/dev/griboo/griboo-engine/griboo-engine.py")
griboo_engine = importlib.util.module_from_spec(spec)
sys.modules["griboo_engine"] = griboo_engine
spec.loader.exec_module(griboo_engine)

from griboo_engine import apply_push_animation_with_hand

def test_easing():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    
    # Config with linear easing
    config_linear = {'type': 'push_from_left', 'duration': 1.0, 'easing': 'linear'}
    # Config with ease_out easing
    config_ease_out = {'type': 'push_from_left', 'duration': 1.0, 'easing': 'ease_out'}
    
    # At 50% of frames (frame 15 of 30)
    # Linear should be exactly 50% progress
    # Ease out should be > 50% progress (starts fast)
    
    # We can't easily check the exact pixel values without reverse engineering the offset logic perfectly,
    # but we can check if the results are DIFFERENT.
    
    res_linear = apply_push_animation_with_hand(frame.copy(), config_linear, 15, 30, 30, None, None, 0, 0)
    res_ease_out = apply_push_animation_with_hand(frame.copy(), config_ease_out, 15, 30, 30, None, None, 0, 0)
    
    # Actually, let's mock the easing_function in griboo_engine to verify it's called with correct type
    # But that's hard with the import method.
    
    # Let's just rely on the fact that different easings produce different offsets.
    # We need a frame with content to see the difference.
    frame[:, :] = 255
    frame[:, :50] = 0 # Left half black, Right half white
    
    # Push from left (moves right)
    # Linear at 50%: Offset = 50. Result: [0..50] is new content (black), [50..100] is old content (white)?
    # Wait, logic:
    # offset = w * progress
    # result[:, :offset] = frame[:, w-offset:]
    
    # Linear: progress = 0.5. offset = 50.
    # result[:, :50] = frame[:, 50:] (Right half, White)
    # So result is White on left, White on right? No.
    # frame[:, 50:] is White.
    # So result[:, :50] becomes White.
    # result[:, 50:] remains White (initialized to 255).
    # So Linear -> All White.
    
    # Ease Out: progress > 0.5 (e.g. 0.8). offset = 80.
    # result[:, :80] = frame[:, 20:] (Mix of Black and White)
    # frame[:, 20:50] is Black. frame[:, 50:] is White.
    # So result[:, :30] becomes Black. result[:, 30:80] becomes White.
    
    # So they should be different.
    
    if np.array_equal(res_linear, res_ease_out):
        print("FAIL: Linear and Ease Out produced identical results (Easing parameter might be ignored)")
    else:
        print("SUCCESS: Linear and Ease Out produced different results")

if __name__ == "__main__":
    test_easing()
