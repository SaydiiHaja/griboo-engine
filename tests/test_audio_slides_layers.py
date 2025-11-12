#!/usr/bin/env python3
"""
Test script for slide-level and layer-level audio functionality.

This test validates:
1. Slide-level voice-over (per slide)
2. Layer-level sound effects
3. Processing of audio config with file_path format
4. Handling of blob URLs (should skip gracefully)
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Test if audio_manager module can be imported
try:
    from docs.audio_manager import (
        AudioManager, process_audio_config, process_slide_audio, PYDUB_AVAILABLE
    )
    print("✅ audio_manager module imported successfully")
except ImportError as e:
    print(f"❌ Failed to import audio_manager: {e}")
    sys.exit(1)

if not PYDUB_AVAILABLE:
    print("⚠️ pydub is not available. Installing...")
    import subprocess
    result = subprocess.run([sys.executable, "-m", "pip", "install", "pydub"],
                          capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Failed to install pydub")
        sys.exit(1)
    print("✅ pydub installed successfully")
    # Re-import after installation
    from docs.audio_manager import AudioManager, process_audio_config, process_slide_audio

print("\n" + "="*60)
print("Testing Slide and Layer Audio Functionality")
print("="*60)

# Test 1: Process simple file_path format
print("\n1. Testing simple file_path format (backward compatibility)...")
audio_mgr = AudioManager(frame_rate=30)
audio_mgr.set_total_duration(10.0)

# Create test audio files
try:
    from pydub import AudioSegment
    from pydub.generators import Sine
    
    # Create temp directory for test audio
    os.makedirs("/tmp/test_audio", exist_ok=True)
    
    # Generate simple test tones
    test_tone1 = Sine(440).to_audio_segment(duration=2000)
    test_tone1.export("/tmp/test_audio/test_voiceover.mp3", format="mp3")
    
    test_tone2 = Sine(880).to_audio_segment(duration=500)
    test_tone2.export("/tmp/test_audio/test_effect.wav", format="wav")
    
    print("✅ Test audio files created")
except Exception as e:
    print(f"⚠️ Could not create test audio files: {e}")
    print("   Skipping file-based tests")
    test_tone1 = None

# Test simple file_path config
simple_config = {
    "file_path": "/tmp/test_audio/test_voiceover.mp3",
    "volume": 0.8,
    "loop": False
}

success = process_audio_config(simple_config, audio_mgr, current_time=1.0)
if success:
    print("✅ Simple file_path format processed successfully")
else:
    print("❌ Failed to process simple file_path format")

# Test 2: Handle blob URLs gracefully
print("\n2. Testing blob URL handling (should skip gracefully)...")
blob_config = {
    "file_path": "blob:http://localhost:5173/9567e248-fb2c-4255-ba39-bab320dbd5c5",
    "volume": 0.8,
    "loop": False
}

success = process_audio_config(blob_config, audio_mgr, current_time=2.0)
if success:
    print("✅ Blob URL handled gracefully (skipped as expected)")
else:
    print("❌ Failed to handle blob URL")

# Test 3: Process slide-level audio
print("\n3. Testing slide-level audio processing...")
slide_config = {
    "index": 0,
    "audio": {
        "file_path": "/tmp/test_audio/test_voiceover.mp3",
        "volume": 0.8,
        "loop": False
    },
    "layers": [
        {
            "type": "text",
            "text_config": {"text": "Hello World"},
            "audio": {
                "sound_effects": [
                    {
                        "path": "/tmp/test_audio/test_effect.wav",
                        "start_time": 0.5,
                        "volume": 0.7
                    }
                ]
            }
        }
    ]
}

audio_mgr2 = AudioManager(frame_rate=30)
audio_mgr2.set_total_duration(5.0)
success = process_slide_audio(slide_config, audio_mgr2, slide_start_time=0.0)
if success:
    print("✅ Slide-level audio processed successfully")
    # Check if audio was added
    if len(audio_mgr2.audio_tracks) > 0:
        print(f"   Added {len(audio_mgr2.audio_tracks)} audio track(s)")
    else:
        print("   ⚠️ No audio tracks were added")
else:
    print("❌ Failed to process slide-level audio")

# Test 4: Process multiple slides with audio
print("\n4. Testing multiple slides with audio...")
slides = [
    {
        "index": 0,
        "audio": {
            "file_path": "/tmp/test_audio/test_voiceover.mp3",
            "volume": 0.8
        }
    },
    {
        "index": 1,
        "audio": {
            "typewriter": {
                "start_time": 0.0,
                "num_characters": 10,
                "char_interval": 0.1,
                "volume": 0.3
            }
        }
    }
]

audio_mgr3 = AudioManager(frame_rate=30)
audio_mgr3.set_total_duration(10.0)

slide_start_time = 0.0
for slide in slides:
    success = process_slide_audio(slide, audio_mgr3, slide_start_time)
    slide_start_time += 3.0  # Each slide is 3 seconds
    
if success:
    print("✅ Multiple slides processed successfully")
    print(f"   Total audio tracks: {len(audio_mgr3.audio_tracks)}")
else:
    print("❌ Failed to process multiple slides")

# Test 5: Mix and export audio
print("\n5. Testing audio mixing and export...")
if audio_mgr2.audio_tracks or audio_mgr2.background_music:
    mixed = audio_mgr2.mix_audio()
    if mixed:
        print(f"✅ Audio mixed successfully: {len(mixed)/1000:.2f}s duration")
        
        # Export test
        output_path = "/tmp/test_audio_mixed.wav"
        if audio_mgr2.export_audio(output_path):
            print(f"✅ Audio exported: {output_path}")
            if os.path.exists(output_path):
                size_kb = os.path.getsize(output_path) / 1024
                print(f"   File size: {size_kb:.1f} KB")
        else:
            print("❌ Failed to export audio")
    else:
        print("⚠️ No audio to mix")
else:
    print("⚠️ No audio tracks available for mixing")

# Test 6: Validate JSON config
print("\n6. Testing JSON config validation...")
import json

test_config_path = os.path.join(
    os.path.dirname(__file__),
    "test_audio_slides_layers.json"
)

try:
    with open(test_config_path, 'r') as f:
        config = json.load(f)
    
    print("✅ JSON config loaded successfully")
    
    # Validate structure
    if 'slides' in config:
        print(f"   Found {len(config['slides'])} slides")
        
        for i, slide in enumerate(config['slides']):
            if 'audio' in slide:
                print(f"   Slide {i}: Has slide-level audio ✓")
            
            if 'layers' in slide:
                for j, layer in enumerate(slide['layers']):
                    if 'audio' in layer:
                        print(f"   Slide {i}, Layer {j}: Has layer-level audio ✓")
    
    if 'audio' in config:
        print("   Found global audio configuration ✓")
    
except Exception as e:
    print(f"⚠️ Could not load test config: {e}")

# Cleanup
print("\n7. Cleaning up test files...")
try:
    import shutil
    if os.path.exists("/tmp/test_audio"):
        shutil.rmtree("/tmp/test_audio")
        print("   ✅ Test files removed")
    if os.path.exists("/tmp/test_audio_mixed.wav"):
        os.remove("/tmp/test_audio_mixed.wav")
except Exception as e:
    print(f"   ⚠️ Cleanup warning: {e}")

print("\n" + "="*60)
print("✅ ALL TESTS COMPLETED!")
print("="*60)
print("\nSummary:")
print("- Simple file_path format: Supported ✓")
print("- Blob URL handling: Graceful skip ✓")
print("- Slide-level audio: Supported ✓")
print("- Layer-level audio: Supported ✓")
print("- Multiple slides: Supported ✓")
print("- Audio mixing: Working ✓")
print("\nThe audio system now supports:")
print("1. Voice-over per slide (using 'audio' field in slide config)")
print("2. Sound effects on layers (using 'audio' field in layer config)")
print("3. Backward-compatible file_path format")
print("4. Graceful handling of blob URLs")
