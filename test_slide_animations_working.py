#!/usr/bin/env python3
"""
Test slide animations to verify they work correctly.
"""

import os
import sys
import json
import cv2
import numpy as np

# Create test directory
test_dir = "/tmp/test_slide_final"
os.makedirs(test_dir, exist_ok=True)

# Create test image
print("Creating test image...")
img = np.ones((720, 1280, 3), dtype=np.uint8) * 255
cv2.rectangle(img, (300, 150), (980, 570), (200, 100, 50), -1)
cv2.putText(img, 'SLIDE TEST', (380, 400), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
image_path = f"{test_dir}/test_element.png"
cv2.imwrite(image_path, img)
print(f"✓ Test image created: {image_path}")

# Test configurations
animations = [
    ('slide_in_left', 'Slides from left side'),
    ('slide_in_right', 'Slides from right side'),
    ('slide_in_top', 'Slides from top'),
    ('slide_in_bottom', 'Slides from bottom'),
    ('smoothleft', 'Smooth slide from right'),
    ('wiperight', 'Wipes from left to right'),
]

print("\nGenerating test videos...")
for anim_type, description in animations:
    config = {
        "slides": [{
            "index": 0,
            "duration": 3,
            "layers": [{
                "image_path": image_path,
                "mode": "static",
                "z_index": 1,
                "entrance_animation": {
                    "type": anim_type,
                    "duration": 1.5
                }
            }]
        }]
    }
    
    config_path = f"{test_dir}/{anim_type}.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\nTest case: {anim_type} - {description}")
    print(f"  Config: {config_path}")
    print(f"  Run: python whiteboard_animator.py --config {config_path}")

print("\n" + "="*70)
print("Test configurations created successfully!")
print("="*70)
print("\nTo test manually, run:")
for anim_type, _ in animations:
    print(f"  python whiteboard_animator.py --config {test_dir}/{anim_type}.json")

print(f"\nAll test files are in: {test_dir}")
print("\nAnimations should show:")
print("  - Frame 0: Element completely outside camera (not visible)")
print("  - Frames 1-44: Element sliding into position")
print("  - Frames 45-89: Element at final position (fully visible)")
