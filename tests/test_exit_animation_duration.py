#!/usr/bin/env python3
"""
Test exit animation duration handling.

This test verifies that:
1. Exit animations don't trigger the duration warning
2. Exit animations are properly accounted for in the total slide duration
3. The duration breakdown is correctly displayed
"""

import os
import sys
import json

# Create test directory
test_dir = "/tmp/test_exit_duration"
os.makedirs(test_dir, exist_ok=True)

# Use existing demo image
image_path = "demo/1.jpg"
print(f"Using test image: {image_path}")

# Test configurations
test_cases = [
    {
        'name': 'slide_out_left',
        'description': 'Slides out to the left - should NOT show duration warning',
        'duration': 8,
        'exit_duration': 0.8,
        'skip_rate': 10,
        'expected_warning': False
    },
    {
        'name': 'slide_out_right',
        'description': 'Slides out to the right - should NOT show duration warning',
        'duration': 8,
        'exit_duration': 1.0,
        'skip_rate': 10,
        'expected_warning': False
    },
    {
        'name': 'fade_out',
        'description': 'Fades out - should NOT show duration warning',
        'duration': 8,
        'exit_duration': 0.5,
        'skip_rate': 10,
        'expected_warning': False
    },
    {
        'name': 'multiple_exits',
        'description': 'Multiple layers with exit animations',
        'duration': 10,
        'exit_duration': [0.8, 1.0],  # Two layers
        'skip_rate': 10,
        'expected_warning': False
    }
]

print("\n" + "="*70)
print("Generating test configurations...")
print("="*70)

for test in test_cases:
    if test['name'] == 'multiple_exits':
        # Special case: multiple layers
        config = {
            "slides": [{
                "index": 0,
                "duration": test['duration'],
                "layers": [
                    {
                        "image_path": image_path,
                        "mode": "static",
                        "z_index": 1,
                        "skip_rate": test['skip_rate'],
                        "exit_animation": {
                            "type": "slide_out_left",
                            "duration": test['exit_duration'][0]
                        }
                    },
                    {
                        "image_path": image_path,
                        "mode": "static",
                        "z_index": 2,
                        "position": {"x": 100, "y": 100},
                        "skip_rate": test['skip_rate'],
                        "exit_animation": {
                            "type": "fade_out",
                            "duration": test['exit_duration'][1]
                        }
                    }
                ]
            }]
        }
    else:
        config = {
            "slides": [{
                "index": 0,
                "duration": test['duration'],
                "layers": [{
                    "image_path": image_path,
                    "mode": "static",
                    "z_index": 1,
                    "skip_rate": test['skip_rate'],
                    "exit_animation": {
                        "type": test['name'],
                        "duration": test['exit_duration']
                    }
                }]
            }]
        }
    
    config_path = f"{test_dir}/{test['name']}.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\n✓ Test: {test['name']}")
    print(f"  Description: {test['description']}")
    print(f"  Duration: {test['duration']}s")
    if isinstance(test['exit_duration'], list):
        print(f"  Exit durations: {test['exit_duration']}")
        total_exit = sum(test['exit_duration'])
    else:
        print(f"  Exit duration: {test['exit_duration']}s")
        total_exit = test['exit_duration']
    print(f"  Expected warning: {'YES' if test['expected_warning'] else 'NO'}")
    print(f"  Config: {config_path}")

print("\n" + "="*70)
print("Expected Behavior")
print("="*70)
print("""
When you run these tests, you should see:

1. Exit animation time is reported separately:
   ⏱️ Animation: X.XXs (XXX frames)
   ⏱️ Exit animations: X.XXs (XX frames)
   ⏱️ Final hold: X.XXs (XXX frames)
   ⏱️ Total duration: X.XXs

2. NO warning should appear like:
   ⚠️ Warning: Animation duration (8.40s) exceeds specified duration (8s)
   
3. The total duration should match or be close to the specified duration

4. Exit animations should complete BEFORE any slide transition
""")

print("\n" + "="*70)
print("How to Run Tests")
print("="*70)
print("\nRun these commands to test:")
for test in test_cases:
    print(f"\npython griboo-engine.py --config {test_dir}/{test['name']}.json")
    print(f"  Expected: {test['description']}")

print(f"\n\nAll test files are in: {test_dir}")
print("\nVerify that:")
print("  ✓ Exit animations are shown in the timing breakdown")
print("  ✓ No duration warning appears")
print("  ✓ Total duration matches the specified duration")
print("  ✓ Exit animations complete smoothly before transitions")
