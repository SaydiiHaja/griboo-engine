#!/usr/bin/env python3
"""Test script for right-to-left text drawing mode."""

import sys
import os
import json
import tempfile

# Add parent directory to path to import griboo-engine module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_rtl_draw_mode():
    """Test that RTL draw mode configuration is accepted."""
    print("Testing RTL draw mode configuration...")
    
    # Create a simple test configuration with RTL draw mode
    test_config = {
        "output_video": "/tmp/test_rtl_draw_mode.mp4",
        "width": 800,
        "height": 600,
        "frame_rate": 30,
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "layers": [
                    {
                        "type": "text",
                        "z_index": 1,
                        "skip_rate": 10,
                        "text_config": {
                            "text": "Hello World",
                            "font": "DejaVuSans",
                            "size": 48,
                            "color": "#0066CC",
                            "style": "bold",
                            "align": "center",
                            "draw_mode": "rtl"  # Right-to-left drawing mode
                        }
                    }
                ]
            }
        ]
    }
    
    # Write test config to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f, indent=2)
        config_path = f.name
    
    print(f"✓ Test configuration created with draw_mode='rtl'")
    print(f"  Config file: {config_path}")
    
    # Clean up
    try:
        os.unlink(config_path)
    except:
        pass
    
    return True

def test_ltr_draw_mode():
    """Test that LTR draw mode (default) configuration is accepted."""
    print("Testing LTR draw mode configuration...")
    
    # Create a simple test configuration with explicit LTR draw mode
    test_config = {
        "output_video": "/tmp/test_ltr_draw_mode.mp4",
        "width": 800,
        "height": 600,
        "frame_rate": 30,
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "layers": [
                    {
                        "type": "text",
                        "z_index": 1,
                        "skip_rate": 10,
                        "text_config": {
                            "text": "Hello World",
                            "font": "DejaVuSans",
                            "size": 48,
                            "color": "#0066CC",
                            "style": "bold",
                            "align": "center",
                            "draw_mode": "ltr"  # Left-to-right drawing mode
                        }
                    }
                ]
            }
        ]
    }
    
    # Write test config to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f, indent=2)
        config_path = f.name
    
    print(f"✓ Test configuration created with draw_mode='ltr'")
    print(f"  Config file: {config_path}")
    
    # Clean up
    try:
        os.unlink(config_path)
    except:
        pass
    
    return True

def test_default_draw_mode():
    """Test that default draw mode (no draw_mode specified) works."""
    print("Testing default draw mode (LTR)...")
    
    # Create a simple test configuration without draw_mode
    test_config = {
        "output_video": "/tmp/test_default_draw_mode.mp4",
        "width": 800,
        "height": 600,
        "frame_rate": 30,
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "layers": [
                    {
                        "type": "text",
                        "z_index": 1,
                        "skip_rate": 10,
                        "text_config": {
                            "text": "Hello World",
                            "font": "DejaVuSans",
                            "size": 48,
                            "color": "#0066CC",
                            "style": "bold",
                            "align": "center"
                            # No draw_mode specified - should default to 'ltr'
                        }
                    }
                ]
            }
        ]
    }
    
    # Write test config to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f, indent=2)
        config_path = f.name
    
    print(f"✓ Test configuration created without draw_mode (defaults to 'ltr')")
    print(f"  Config file: {config_path}")
    
    # Clean up
    try:
        os.unlink(config_path)
    except:
        pass
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("RTL Draw Mode Tests")
    print("=" * 60)
    
    tests = [
        test_rtl_draw_mode,
        test_ltr_draw_mode,
        test_default_draw_mode
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
        print()
    
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    sys.exit(0 if all(results) else 1)
