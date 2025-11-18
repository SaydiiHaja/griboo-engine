#!/usr/bin/env python3
"""
Test script to verify all audio files are present and working properly.
This script simulates the audio configuration from text_audio_complete_example.json
and verifies that all referenced audio files exist and can be loaded.
"""

import os
import sys

# Add docs directory to path for imports
docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
if os.path.exists(docs_dir) and docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

from audio_manager import AudioManager

def test_audio_files_exist():
    """Test that all audio files referenced in text_audio_complete_example.json exist."""
    print("\n" + "="*60)
    print("TEST 1: Verifying Audio Files Exist")
    print("="*60)
    
    # List all audio files that should exist based on text_audio_complete_example.json
    required_files = [
        # Voice-overs
        "audio/slide1_voiceover.mp3",
        "audio/slide2_narration.mp3",
        "audio/slide4_explanation.mp3",
        "audio/final_message.mp3",
        
        # Sound effects
        "audio/text_pop.wav",
        "audio/typing_start.wav",
        "audio/typing_end.wav",
        "audio/pencil_start.wav",
        "audio/pencil_finish.wav",
        "audio/swoosh.wav",
        "audio/title_whoosh.wav",
        "audio/subtitle_appear.wav",
        "audio/bullet_1.wav",
        "audio/bullet_2.wav",
        "audio/bullet_3.wav",
        "audio/magic_sparkle.wav",
        "audio/impact_1.wav",
        "audio/impact_2.wav",
        "audio/final_ding.wav",
        "audio/celebration.wav",
        
        # Background music
        "audio/soft_background.mp3",
        
        # Also used in other examples
        "audio/background.mp3",
        "audio/whoosh.wav",
        "audio/text_appear.wav",
    ]
    
    all_exist = True
    missing_files = []
    
    for audio_file in required_files:
        if os.path.exists(audio_file):
            file_size = os.path.getsize(audio_file)
            print(f"✅ {audio_file} ({file_size / 1024:.1f} KB)")
        else:
            print(f"❌ {audio_file} - NOT FOUND")
            all_exist = False
            missing_files.append(audio_file)
    
    print("\n" + "="*60)
    if all_exist:
        print(f"✅ All {len(required_files)} audio files are present!")
        return True
    else:
        print(f"❌ Missing {len(missing_files)} audio files:")
        for f in missing_files:
            print(f"   - {f}")
        return False

def test_audio_loading():
    """Test that audio files can be loaded by the AudioManager."""
    print("\n" + "="*60)
    print("TEST 2: Testing Audio Loading with AudioManager")
    print("="*60)
    
    try:
        # Create audio manager
        audio_mgr = AudioManager(frame_rate=30, sample_rate=44100)
        audio_mgr.set_total_duration(50.0)  # Total duration of all slides
        
        print("\n1. Testing background music loading...")
        success = audio_mgr.load_background_music(
            "audio/soft_background.mp3",
            volume=0.3,
            loop=True,
            fade_in=1.0,
            fade_out=2.0
        )
        if success:
            print("   ✅ Background music loaded successfully")
        else:
            print("   ❌ Failed to load background music")
            return False
        
        # Simulate Slide 1 audio (0-8s)
        print("\n2. Testing Slide 1 audio (voice-over + sound effect)...")
        slide_start = 0.0
        
        # Voice-over
        success = audio_mgr.add_voice_over(
            "audio/slide1_voiceover.mp3",
            start_time=slide_start,
            volume=0.8
        )
        if success:
            print("   ✅ Slide 1 voice-over loaded")
        else:
            print("   ❌ Failed to load slide1_voiceover.mp3")
            return False
        
        # Sound effect
        success = audio_mgr.add_sound_effect(
            "audio/text_pop.wav",
            start_time=slide_start + 0.5,
            volume=0.7
        )
        if success:
            print("   ✅ Text pop sound effect loaded")
        else:
            print("   ❌ Failed to load text_pop.wav")
            return False
        
        # Simulate Slide 2 audio (8-18s)
        print("\n3. Testing Slide 2 audio (typewriter + voice-over + typing sounds)...")
        slide_start = 8.0
        
        # Typewriter sound (generated)
        success = audio_mgr.generate_typewriter_sound(
            start_time=slide_start,
            num_characters=50,
            char_interval=0.08,
            volume=0.4
        )
        if success:
            print("   ✅ Typewriter sound generated")
        else:
            print("   ⚠️ Typewriter sound generation failed (pydub may not be available)")
        
        # Voice-over
        success = audio_mgr.add_voice_over(
            "audio/slide2_narration.mp3",
            start_time=slide_start,
            volume=0.9
        )
        if success:
            print("   ✅ Slide 2 narration loaded")
        else:
            print("   ❌ Failed to load slide2_narration.mp3")
            return False
        
        # Typing sounds
        success = audio_mgr.add_sound_effect(
            "audio/typing_start.wav",
            start_time=slide_start,
            volume=0.6
        )
        if success:
            print("   ✅ Typing start sound loaded")
        else:
            print("   ❌ Failed to load typing_start.wav")
            return False
        
        # Simulate Slide 3 audio (18-30s)
        print("\n4. Testing Slide 3 audio (drawing + pencil sounds)...")
        slide_start = 18.0
        
        # Drawing sound (generated)
        success = audio_mgr.generate_drawing_sound(
            start_time=slide_start,
            duration=8.0,
            volume=0.25
        )
        if success:
            print("   ✅ Drawing sound generated")
        else:
            print("   ⚠️ Drawing sound generation failed (pydub may not be available)")
        
        # Pencil sounds
        for sound_file in ["audio/pencil_start.wav", "audio/swoosh.wav"]:
            success = audio_mgr.add_sound_effect(
                sound_file,
                start_time=slide_start,
                volume=0.5
            )
            if success:
                print(f"   ✅ {sound_file} loaded")
            else:
                print(f"   ❌ Failed to load {sound_file}")
                return False
        
        # Simulate Slide 4 audio (30-40s)
        print("\n5. Testing Slide 4 audio (voice-over + title/bullet sounds)...")
        slide_start = 30.0
        
        # Voice-over
        success = audio_mgr.add_voice_over(
            "audio/slide4_explanation.mp3",
            start_time=slide_start,
            volume=0.85
        )
        if success:
            print("   ✅ Slide 4 explanation loaded")
        else:
            print("   ❌ Failed to load slide4_explanation.mp3")
            return False
        
        # Title and subtitle sounds
        for sound_file in ["audio/title_whoosh.wav", "audio/subtitle_appear.wav"]:
            success = audio_mgr.add_sound_effect(
                sound_file,
                start_time=slide_start + 0.5,
                volume=0.7
            )
            if success:
                print(f"   ✅ {sound_file} loaded")
            else:
                print(f"   ❌ Failed to load {sound_file}")
                return False
        
        # Bullet point sounds
        for i, sound_file in enumerate(["audio/bullet_1.wav", "audio/bullet_2.wav", "audio/bullet_3.wav"]):
            success = audio_mgr.add_sound_effect(
                sound_file,
                start_time=slide_start + 4.0 + i * 1.5,
                volume=0.5
            )
            if success:
                print(f"   ✅ {sound_file} loaded")
            else:
                print(f"   ❌ Failed to load {sound_file}")
                return False
        
        # Simulate Slide 5 audio (40-48s)
        print("\n6. Testing Slide 5 audio (all effects combined)...")
        slide_start = 40.0
        
        # All the various effects
        test_files = [
            ("audio/final_message.mp3", "voice-over"),
            ("audio/magic_sparkle.wav", "sparkle sound"),
            ("audio/impact_1.wav", "impact 1"),
            ("audio/impact_2.wav", "impact 2"),
            ("audio/final_ding.wav", "final ding"),
            ("audio/celebration.wav", "celebration"),
        ]
        
        for sound_file, description in test_files:
            if sound_file.endswith('.mp3'):
                success = audio_mgr.add_voice_over(
                    sound_file,
                    start_time=slide_start,
                    volume=0.9
                )
            else:
                success = audio_mgr.add_sound_effect(
                    sound_file,
                    start_time=slide_start + 0.5,
                    volume=0.7
                )
            
            if success:
                print(f"   ✅ {description} loaded ({sound_file})")
            else:
                print(f"   ❌ Failed to load {sound_file}")
                return False
        
        print("\n" + "="*60)
        print("✅ All audio files loaded successfully!")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\n❌ Error during audio loading test: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("  AUDIO FILES VERIFICATION TEST")
    print("="*60)
    
    all_passed = True
    
    # Test 1: Check files exist
    if not test_audio_files_exist():
        all_passed = False
    
    # Test 2: Try loading with AudioManager
    if not test_audio_loading():
        all_passed = False
    
    # Final summary
    print("\n" + "="*60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\nAll audio files are present and working correctly.")
        print("You can now use text_audio_complete_example.json without warnings.")
        return 0
    else:
        print("❌ SOME TESTS FAILED!")
        print("="*60)
        return 1

if __name__ == "__main__":
    sys.exit(main())
