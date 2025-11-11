#!/usr/bin/env python3
"""Visual test for pen_up behavior in fl.svg"""

import sys
import os
import json

# Create a test configuration for fl.svg with path_follow mode
test_config = {
    "slides": [
        {
            "index": 0,
            "duration": 5,
            "layers": [
                {
                    "type": "shape",
                    "svg_path": "doodle/fl.svg",
                    "svg_sampling_rate": 10,
                    "shape_config": {
                        "color": "#000000",
                        "fill_color": "#333333",
                        "stroke_width": 3
                    },
                    "mode": "path_follow",
                    "skip_rate": 2,
                    "z_index": 1
                }
            ]
        }
    ]
}

# Save test config
config_path = "/tmp/test_pen_up_config.json"
with open(config_path, "w") as f:
    json.dump(test_config, f, indent=2)

print(f"Created test config: {config_path}")
print("Running whiteboard animation with pen_up test...")

# Run the animation
import subprocess
result = subprocess.run(
    ["python", "whiteboard_animator.py", "--config", config_path, "--frame-rate", "15"],
    cwd="/home/runner/work/whiteboard/whiteboard",
    capture_output=True,
    text=True
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)

if result.returncode == 0:
    print("\n✅ Visual test completed successfully!")
    print("Check the generated video to verify no lines between disconnected paths")
    # Find generated video
    import glob
    videos = glob.glob("/home/runner/work/whiteboard/whiteboard/save_videos/*.mp4")
    if videos:
        latest = max(videos, key=os.path.getctime)
        print(f"Generated video: {latest}")
else:
    print(f"\n❌ Visual test failed with return code: {result.returncode}")
    sys.exit(1)
