#!/usr/bin/env python3
"""
Generate a test video to verify the is_closed color fix.

This script creates a comprehensive test configuration with multiple shapes
that use is_closed=True to demonstrate whether the closing lines are properly
colored and visible.
"""

import json
import os
import sys
import subprocess
import time

def create_test_config():
    """
    Create a test configuration with multiple is_closed shapes to verify the fix.
    
    The config includes:
    1. A red triangle (simplest test case)
    2. A blue square (4 points)
    3. A green pentagon (5 points)
    4. Multiple separate closed shapes to test independence
    """
    
    config = {
        "scene_width": 1920,
        "scene_height": 1080,
        "background": "#FFFFFF",
        "sceneCameras": [
            {
                "id": "main_camera",
                "width": 1920,
                "height": 1080,
                "position": {"x": 0.5, "y": 0.5},
                "isDefault": True
            }
        ],
        "layers": [
            # Title
            {
                "id": "title",
                "type": "text",
                "text_config": {
                    "text": "is_closed Color Fix Test",
                    "font": "Arial",
                    "size": 70,
                    "color": [0, 0, 0],
                    "style": "bold",
                    "align": "center"
                },
                "position": {"x": 960, "y": 80},
                "z_index": 10,
                "draw_duration": 1.5
            },
            
            # Test 1: Red Triangle
            {
                "id": "triangle",
                "type": "shape",
                "mode": "draw",
                "width": 300,
                "height": 300,
                "position": {"x": 300, "y": 300},
                "z_index": 1,
                "path_config": [
                    {"x": 50, "y": 250},   # Bottom left
                    {"x": 250, "y": 250},  # Bottom right
                    {"x": 150, "y": 50},   # Top
                    {"x": 50, "y": 250, "pen_up": True, "is_closed": True}  # Back to start
                ],
                "shape_config": {
                    "color": "#FF0000",
                    "stroke_width": 5
                }
            },
            
            # Label for triangle
            {
                "id": "triangle_label",
                "type": "text",
                "text_config": {
                    "text": "Red Triangle",
                    "font": "Arial",
                    "size": 30,
                    "color": [255, 0, 0],
                    "align": "center"
                },
                "position": {"x": 300, "y": 600},
                "z_index": 11,
                "draw_duration": 0.5
            },
            
            # Test 2: Blue Square
            {
                "id": "square",
                "type": "shape",
                "mode": "draw",
                "width": 300,
                "height": 300,
                "position": {"x": 960, "y": 300},
                "z_index": 2,
                "path_config": [
                    {"x": 50, "y": 50},    # Top left
                    {"x": 250, "y": 50},   # Top right
                    {"x": 250, "y": 250},  # Bottom right
                    {"x": 50, "y": 250},   # Bottom left
                    {"x": 50, "y": 50, "pen_up": True, "is_closed": True}  # Back to start
                ],
                "shape_config": {
                    "color": "#0000FF",
                    "stroke_width": 5
                }
            },
            
            # Label for square
            {
                "id": "square_label",
                "type": "text",
                "text_config": {
                    "text": "Blue Square",
                    "font": "Arial",
                    "size": 30,
                    "color": [0, 0, 255],
                    "align": "center"
                },
                "position": {"x": 960, "y": 600},
                "z_index": 12,
                "draw_duration": 0.5
            },
            
            # Test 3: Green Pentagon
            {
                "id": "pentagon",
                "type": "shape",
                "mode": "draw",
                "width": 300,
                "height": 300,
                "position": {"x": 1620, "y": 300},
                "z_index": 3,
                "path_config": [
                    {"x": 150, "y": 50},   # Top
                    {"x": 250, "y": 130},  # Top right
                    {"x": 210, "y": 250},  # Bottom right
                    {"x": 90, "y": 250},   # Bottom left
                    {"x": 50, "y": 130},   # Top left
                    {"x": 150, "y": 50, "pen_up": True, "is_closed": True}  # Back to start
                ],
                "shape_config": {
                    "color": "#00FF00",
                    "stroke_width": 5
                }
            },
            
            # Label for pentagon
            {
                "id": "pentagon_label",
                "type": "text",
                "text_config": {
                    "text": "Green Pentagon",
                    "font": "Arial",
                    "size": 30,
                    "color": [0, 255, 0],
                    "align": "center"
                },
                "position": {"x": 1620, "y": 600},
                "z_index": 13,
                "draw_duration": 0.5
            },
            
            # Instructions at bottom
            {
                "id": "instructions",
                "type": "text",
                "text_config": {
                    "text": "Check: All closing lines should be visible in the correct color (no white gaps)",
                    "font": "Arial",
                    "size": 40,
                    "color": [50, 50, 50],
                    "align": "center"
                },
                "position": {"x": 960, "y": 900},
                "z_index": 14,
                "draw_duration": 1.0
            }
        ]
    }
    
    return config


def generate_test_video(config_path, output_path):
    """
    Generate a test video using griboo-engine.py.
    
    Args:
        config_path: Path to the JSON config file
        output_path: Path where the output video should be saved
    
    Returns:
        bool: True if video generation succeeded, False otherwise
    """
    
    print("\n" + "="*80)
    print("GENERATING TEST VIDEO")
    print("="*80)
    print(f"Config: {config_path}")
    print(f"Output: {output_path}")
    print()
    
    # Run griboo-engine.py with the config
    cmd = [
        "python3",
        "griboo-engine.py",
        "--config", config_path,
        "--mode", "draw",
        "--quality-preset", "draft",  # Use draft quality for faster generation
        "--output-dir", os.path.dirname(output_path)
    ]
    
    print(f"Running: {' '.join(cmd)}")
    print()
    
    try:
        # Run the command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        # Print output
        print("STDOUT:")
        print(result.stdout)
        if result.stderr:
            print("\nSTDERR:")
            print(result.stderr)
        
        # Check if successful
        if result.returncode == 0:
            print(f"\n✅ Video generation completed successfully")
            
            # Check if output file exists
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"✅ Output file created: {output_path} ({file_size} bytes)")
                return True
            else:
                # Try to find the generated file
                output_dir = os.path.dirname(output_path)
                mp4_files = [f for f in os.listdir(output_dir) if f.endswith('.mp4')]
                if mp4_files:
                    actual_output = os.path.join(output_dir, mp4_files[-1])
                    print(f"✅ Output file found: {actual_output}")
                    return True
                else:
                    print(f"❌ Output file not found at expected path")
                    return False
        else:
            print(f"\n❌ Video generation failed with return code {result.returncode}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"\n❌ Video generation timed out after 5 minutes")
        return False
    except Exception as e:
        print(f"\n❌ Error during video generation: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function."""
    
    print("\n" + "="*80)
    print("TEST: is_closed Color Fix - Video Generation")
    print("="*80)
    print()
    print("This test generates a video with multiple is_closed shapes to verify")
    print("that closing lines are properly colored and visible.")
    print()
    
    # Create test config
    print("Step 1: Creating test configuration...")
    config = create_test_config()
    config_path = "/tmp/test_is_closed_video.json"
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Config saved to: {config_path}")
    print()
    
    # Generate video
    print("Step 2: Generating test video...")
    output_path = "/tmp/test_is_closed_video.mp4"
    
    # Change to the repo directory
    repo_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_dir)
    print(f"Working directory: {os.getcwd()}")
    print()
    
    success = generate_test_video(config_path, output_path)
    
    # Results
    print("\n" + "="*80)
    print("TEST RESULTS")
    print("="*80)
    
    if success:
        print("✅ TEST PASSED: Video generated successfully")
        print()
        print("VERIFICATION STEPS:")
        print("1. Open the generated video file")
        print("2. Check that all three shapes are fully closed:")
        print("   - Red triangle should have all 3 sides visible")
        print("   - Blue square should have all 4 sides visible")
        print("   - Green pentagon should have all 5 sides visible")
        print("3. Verify that closing lines match the shape color:")
        print("   - NO white or empty gaps should appear")
        print("   - The final line connecting back to start should be the same color")
        print()
        print(f"Video location: {output_path}")
        
        # Try to find actual output if different
        output_dir = os.path.dirname(output_path)
        mp4_files = sorted([f for f in os.listdir(output_dir) if f.endswith('.mp4')])
        if mp4_files:
            print(f"\nGenerated video files in {output_dir}:")
            for f in mp4_files:
                full_path = os.path.join(output_dir, f)
                size = os.path.getsize(full_path)
                print(f"  - {f} ({size:,} bytes)")
        
        return 0
    else:
        print("❌ TEST FAILED: Video generation failed")
        print()
        print("Please check the error messages above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
