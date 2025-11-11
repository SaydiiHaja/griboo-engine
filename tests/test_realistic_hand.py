#!/usr/bin/env python3
"""
Test script to verify realistic hand movement and horizontal coloriage pattern.
"""
import os
import sys
import json
import subprocess
from pathlib import Path

def test_horizontal_coloriage():
    """Test horizontal coloriage pattern."""
    # Create a simple test image
    test_image_path = "/tmp/test_horizontal_coloriage.png"
    
    # Create a test image with some colored shapes using PIL
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (300, 200), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a simple colored rectangle
    draw.rectangle([50, 50, 250, 150], fill='blue', outline='black', width=2)
    img.save(test_image_path)
    
    # Create test configuration with horizontal coloriage
    config = {
        "output_video": "/tmp/test_horizontal_coloriage_output.mp4",
        "layers": [
            {
                "image_path": test_image_path,
                "mode": "coloriage",
                "coloriage_pattern": "horizontal",
                "skip_rate": 3,
                "duration": 5
            }
        ]
    }
    
    config_path = "/tmp/test_horizontal_coloriage_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("\n▶️  Running whiteboard animator with horizontal coloriage mode...")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    animator_script = os.path.join(script_dir, 'whiteboard_animator.py')
    
    result = subprocess.run(
        [sys.executable, animator_script, '--config', config_path],
        capture_output=True,
        text=True
    )
    
    print("\n📋 Output:")
    print(result.stdout)
    if result.stderr:
        print("\n⚠️  Errors:")
        print(result.stderr)
    
    # Check if output was created
    if result.returncode == 0:
        if os.path.exists("/tmp/test_horizontal_coloriage_output.mp4"):
            print("✅ Horizontal coloriage test PASSED - video created")
            return True
        else:
            print("❌ Horizontal coloriage test FAILED - no video output")
            return False
    else:
        print(f"❌ Horizontal coloriage test FAILED - exit code {result.returncode}")
        return False


def test_diagonal_coloriage():
    """Test diagonal coloriage pattern (default)."""
    test_image_path = "/tmp/test_diagonal_coloriage.png"
    
    # Create a test image
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (300, 200), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a simple colored circle
    draw.ellipse([75, 50, 225, 150], fill='red', outline='black', width=2)
    img.save(test_image_path)
    
    # Create test configuration with diagonal coloriage
    config = {
        "output_video": "/tmp/test_diagonal_coloriage_output.mp4",
        "layers": [
            {
                "image_path": test_image_path,
                "mode": "coloriage",
                "coloriage_pattern": "diagonal",
                "skip_rate": 3,
                "duration": 5
            }
        ]
    }
    
    config_path = "/tmp/test_diagonal_coloriage_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("\n▶️  Running whiteboard animator with diagonal coloriage mode...")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    animator_script = os.path.join(script_dir, 'whiteboard_animator.py')
    
    result = subprocess.run(
        [sys.executable, animator_script, '--config', config_path],
        capture_output=True,
        text=True
    )
    
    print("\n📋 Output:")
    print(result.stdout)
    if result.stderr:
        print("\n⚠️  Errors:")
        print(result.stderr)
    
    # Check if output was created
    if result.returncode == 0:
        if os.path.exists("/tmp/test_diagonal_coloriage_output.mp4"):
            print("✅ Diagonal coloriage test PASSED - video created")
            return True
        else:
            print("❌ Diagonal coloriage test FAILED - no video output")
            return False
    else:
        print(f"❌ Diagonal coloriage test FAILED - exit code {result.returncode}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Realistic Hand Movement & Coloriage Patterns")
    print("=" * 60)
    
    test1_passed = test_horizontal_coloriage()
    test2_passed = test_diagonal_coloriage()
    
    print("\n" + "=" * 60)
    if test1_passed and test2_passed:
        print("🎉 All tests PASSED!")
        print("=" * 60)
        return 0
    else:
        print("❌ Some tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
