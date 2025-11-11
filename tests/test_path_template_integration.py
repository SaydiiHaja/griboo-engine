#!/usr/bin/env python3
"""
Test script to verify path_template integration with whiteboard_animator.

This test creates a simple animation using the path_template system instead of
direct path_extractor calls.
"""

import json
import os
import sys
from pathlib import Path

# Test configuration
TEST_CONFIG = {
    "canvas_width": 1920,
    "canvas_height": 1080,
    "slides": [
        {
            "index": 0,
            "duration": 5,
            "background": "#FFFFFF",
            "layers": [
                {
                    "type": "shape",
                    "path_template": "/tmp/arrow_template.json",
                    "width": 400,
                    "height": 400,
                    "scale_factor": 0.5,
                    "position": {"x": 500, "y": 300},
                    "svg_reverse": False,
                    "shape_config": {
                        "color": "#3498DB",
                        "fill_color": "#AED6F1",
                        "stroke_width": 4
                    },
                    "z_index": 1,
                    "skip_rate": 6,
                    "mode": "draw"
                },
                {
                    "type": "text",
                    "text_config": {
                        "text": "Path Template Test",
                        "font": "DejaVuSans",
                        "size": 48,
                        "color": "#2C3E50",
                        "align": "center"
                    },
                    "position": {"x": 0, "y": 800},
                    "z_index": 2,
                    "mode": "static"
                }
            ]
        }
    ]
}

def main():
    """Run the integration test."""
    print("="*60)
    print("Path Template Integration Test")
    print("="*60)
    
    # Create test config file
    config_path = "/tmp/test_path_template_config.json"
    with open(config_path, 'w') as f:
        json.dump(TEST_CONFIG, f, indent=2)
    print(f"\n✅ Test config created: {config_path}")
    
    # Import whiteboard_animator
    try:
        import whiteboard_animator
        print("✅ whiteboard_animator imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import whiteboard_animator: {e}")
        return 1
    
    # Test that process_multiple_images can handle the config
    print("\n" + "="*60)
    print("Running animation with path_template...")
    print("="*60)
    
    try:
        result = whiteboard_animator.process_multiple_images(
            image_paths=[],  # No images, using layers only
            split_len=15,
            frame_rate=30,
            object_skip_rate=8,
            bg_object_skip_rate=20,
            main_img_duration=5,
            per_slide_config=TEST_CONFIG,
            save_path_param="/tmp/test_output"
        )
        
        if result["status"]:
            print("\n" + "="*60)
            print("✅ SUCCESS!")
            print("="*60)
            print(f"Video generated: {result['message']}")
            print(f"Videos generated: {result.get('videos_generated', 1)}")
            
            # Check if the file exists
            if os.path.exists(result['message']):
                file_size = os.path.getsize(result['message'])
                print(f"File size: {file_size} bytes ({file_size / 1024 / 1024:.2f} MB)")
            return 0
        else:
            print("\n" + "="*60)
            print("❌ FAILED!")
            print("="*60)
            print(f"Error: {result['message']}")
            return 1
            
    except Exception as e:
        print("\n" + "="*60)
        print("❌ EXCEPTION!")
        print("="*60)
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
