#!/usr/bin/env python3
"""
Minimal working example demonstrating the new audio features.

This script shows how to use:
1. Slide-level voice-over
2. Layer-level sound effects
3. Global background music

Usage:
    python3 minimal_audio_example.py
"""

import sys
import os

# Add the parent and docs directories to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
docs_dir = os.path.join(parent_dir, 'docs')
sys.path.insert(0, parent_dir)
sys.path.insert(0, docs_dir)

from audio_manager import AudioManager, process_audio_config, process_slide_audio

def main():
    print("="*60)
    print("Minimal Audio Configuration Example")
    print("="*60)
    
    # Create audio manager
    audio_mgr = AudioManager(frame_rate=30)
    audio_mgr.set_total_duration(10.0)
    
    # Example 1: Global background music
    print("\n1. Global Background Music")
    global_config = {
        "background_music": {
            "path": "audio/background.mp3",
            "volume": 0.3,
            "loop": True
        }
    }
    print(f"   Config: {global_config}")
    # Note: Won't actually load since file doesn't exist, but shows the structure
    process_audio_config(global_config, audio_mgr)
    
    # Example 2: Slide-level voice-over (SIMPLE FORMAT)
    print("\n2. Slide-Level Voice-Over (Simple Format)")
    slide_config = {
        "index": 0,
        "audio": {
            "file_path": "audio/slide1_voiceover.mp3",
            "volume": 0.8,
            "loop": False
        },
        "layers": []
    }
    print(f"   Config: {slide_config['audio']}")
    process_slide_audio(slide_config, audio_mgr, slide_start_time=0.0)
    
    # Example 3: Layer-level sound effects
    print("\n3. Layer-Level Sound Effects")
    slide_with_layer_audio = {
        "index": 1,
        "layers": [
            {
                "type": "text",
                "text_config": {"text": "Hello World"},
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/whoosh.wav",
                            "start_time": 0.5,
                            "volume": 0.7
                        }
                    ]
                }
            }
        ]
    }
    print(f"   Config: {slide_with_layer_audio['layers'][0]['audio']}")
    process_slide_audio(slide_with_layer_audio, audio_mgr, slide_start_time=5.0)
    
    # Example 4: Handling blob URLs (should skip gracefully)
    print("\n4. Blob URL Handling (Graceful Skip)")
    blob_config = {
        "file_path": "blob:http://localhost:5173/abc123",
        "volume": 0.8
    }
    print(f"   Config: {blob_config}")
    process_audio_config(blob_config, audio_mgr)
    
    print("\n" + "="*60)
    print("✅ All examples demonstrated successfully!")
    print("="*60)
    
    print("\nComplete Working Example:")
    print("-" * 60)
    complete_example = {
        "scene_width": 1920,
        "scene_height": 1080,
        "audio": {
            "background_music": {
                "path": "audio/background.mp3",
                "volume": 0.3,
                "loop": True
            }
        },
        "slides": [
            {
                "index": 0,
                "duration": 5,
                "audio": {
                    "file_path": "audio/slide1_voiceover.mp3",
                    "volume": 0.8,
                    "loop": False
                },
                "layers": [
                    {
                        "type": "text",
                        "text_config": {"text": "Welcome"},
                        "position": {"x": 960, "y": 540},
                        "audio": {
                            "sound_effects": [
                                {
                                    "path": "audio/text_appear.wav",
                                    "start_time": 0.5,
                                    "volume": 0.7
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    
    import json
    print(json.dumps(complete_example, indent=2))
    
    print("\n" + "="*60)
    print("Save this configuration to a JSON file and use it with:")
    print("  python griboo-engine.py --config your_config.json")
    print("="*60)

if __name__ == "__main__":
    main()
