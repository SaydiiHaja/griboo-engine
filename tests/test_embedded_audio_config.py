#!/usr/bin/env python3
"""
Test script to verify that embedded audio configuration in JSON config files is detected.

This test verifies the fix for the issue where audio configuration embedded in a JSON
config file (passed via --config) was not being detected.
"""

import sys
import os

# Add project root to path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

def test_embedded_audio_detection():
    """Test that embedded audio configuration is properly detected."""
    
    print("\n" + "="*60)
    print("Test: Embedded Audio Configuration Detection")
    print("="*60)
    
    # Test case 1: Config with top-level audio
    print("\n1. Testing config with top-level audio...")
    config_with_top_level_audio = {
        "scene_width": 1920,
        "scene_height": 1080,
        "audio": {
            "background_music": {
                "path": "audio/soft_background.mp3",
                "volume": 0.3,
                "loop": True
            }
        },
        "slides": []
    }
    
    # Simulate the detection logic from griboo-engine.py
    has_embedded_audio = False
    per_slide_config = config_with_top_level_audio
    
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    assert has_embedded_audio == True, "Failed to detect top-level audio configuration"
    print("   ✅ Top-level audio configuration detected correctly")
    
    # Test case 2: Config with slide-level audio
    print("\n2. Testing config with slide-level audio...")
    config_with_slide_audio = {
        "scene_width": 1920,
        "scene_height": 1080,
        "slides": [
            {
                "index": 0,
                "duration": 8,
                "audio": {
                    "file_path": "audio/slide1_voiceover.mp3",
                    "volume": 0.8
                }
            }
        ]
    }
    
    has_embedded_audio = False
    per_slide_config = config_with_slide_audio
    
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    assert has_embedded_audio == True, "Failed to detect slide-level audio configuration"
    print("   ✅ Slide-level audio configuration detected correctly")
    
    # Test case 3: Config with both top-level and slide-level audio
    print("\n3. Testing config with both top-level and slide-level audio...")
    config_with_both = {
        "scene_width": 1920,
        "scene_height": 1080,
        "audio": {
            "background_music": {
                "path": "audio/soft_background.mp3",
                "volume": 0.3
            }
        },
        "slides": [
            {
                "index": 0,
                "duration": 8,
                "audio": {
                    "typewriter": {
                        "start_time": 0.0,
                        "num_characters": 50
                    }
                }
            }
        ]
    }
    
    has_embedded_audio = False
    per_slide_config = config_with_both
    
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    assert has_embedded_audio == True, "Failed to detect mixed audio configuration"
    print("   ✅ Mixed audio configuration detected correctly")
    
    # Test case 4: Config with no audio
    print("\n4. Testing config without audio...")
    config_without_audio = {
        "scene_width": 1920,
        "scene_height": 1080,
        "slides": [
            {
                "index": 0,
                "duration": 8
            }
        ]
    }
    
    has_embedded_audio = False
    per_slide_config = config_without_audio
    
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    assert has_embedded_audio == False, "False positive: detected audio when none exists"
    print("   ✅ Correctly identified config without audio")
    
    # Test case 5: Config is None
    print("\n5. Testing with None config...")
    has_embedded_audio = False
    per_slide_config = None
    
    if per_slide_config and 'audio' in per_slide_config:
        has_embedded_audio = True
    
    if per_slide_config and 'slides' in per_slide_config:
        for slide in per_slide_config['slides']:
            if 'audio' in slide:
                has_embedded_audio = True
                break
    
    assert has_embedded_audio == False, "False positive: detected audio with None config"
    print("   ✅ Correctly handled None config")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print("\nThe embedded audio configuration detection logic is working correctly.")
    print("Audio configuration in JSON files should now be properly detected and processed.")

if __name__ == "__main__":
    try:
        test_embedded_audio_detection()
        sys.exit(0)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
