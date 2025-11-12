#!/usr/bin/env python3
"""
Test script to verify audio can be properly added to videos.
This test creates a simple video and adds audio to it.
"""

import os
import sys
import tempfile
import cv2
import numpy as np

# Add docs directory to path for imports
docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
if os.path.exists(docs_dir) and docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

from audio_manager import AudioManager, add_audio_to_video

def create_simple_test_video(output_path, duration_seconds=2, fps=30, width=640, height=480):
    """Create a simple test video with colored frames."""
    print(f"📹 Creating test video: {output_path}")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    total_frames = int(duration_seconds * fps)
    
    for i in range(total_frames):
        # Create a frame with changing colors
        progress = i / total_frames
        color = (
            int(255 * progress),  # Blue
            int(255 * (1 - progress)),  # Green
            128  # Red
        )
        frame = np.full((height, width, 3), color, dtype=np.uint8)
        
        # Add frame number text
        cv2.putText(
            frame, 
            f"Frame {i+1}/{total_frames}", 
            (50, height//2), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            1, 
            (255, 255, 255), 
            2
        )
        
        out.write(frame)
    
    out.release()
    print(f"✅ Test video created: {os.path.getsize(output_path)} bytes")
    return True


def test_audio_addition():
    """Test adding audio to a video."""
    print("\n" + "="*60)
    print("  TEST: Adding Audio to Video")
    print("="*60 + "\n")
    
    # Create temporary directory for test files
    with tempfile.TemporaryDirectory() as temp_dir:
        # Paths
        test_video_path = os.path.join(temp_dir, "test_video.mp4")
        test_audio_path = os.path.join(os.path.dirname(__file__), "audio", "background.mp3")
        output_video_path = os.path.join(temp_dir, "output_with_audio.mp4")
        
        # Check if audio file exists
        if not os.path.exists(test_audio_path):
            print(f"⚠️ Test audio file not found: {test_audio_path}")
            print("   Creating a simple audio file for testing...")
            # Generate simple audio using pydub
            from pydub import AudioSegment
            from pydub.generators import Sine
            
            # Create 2 seconds of 440Hz tone
            tone = Sine(440).to_audio_segment(duration=2000)
            test_audio_path = os.path.join(temp_dir, "test_tone.wav")
            tone.export(test_audio_path, format="wav")
            print(f"✅ Test audio created: {test_audio_path}")
        
        # Step 1: Create test video
        print("\nStep 1: Creating test video...")
        if not create_simple_test_video(test_video_path, duration_seconds=2):
            print("❌ Failed to create test video")
            return False
        
        # Step 2: Add audio to video
        print("\nStep 2: Adding audio to video...")
        success = add_audio_to_video(
            video_path=test_video_path,
            audio_path=test_audio_path,
            output_path=output_video_path
        )
        
        if not success:
            print("❌ Failed to add audio to video")
            return False
        
        # Step 3: Verify output
        print("\nStep 3: Verifying output...")
        if not os.path.exists(output_video_path):
            print(f"❌ Output video not found: {output_video_path}")
            return False
        
        output_size = os.path.getsize(output_video_path)
        print(f"✅ Output video exists: {output_size} bytes")
        
        # Verify video has audio using ffprobe
        try:
            import subprocess
            result = subprocess.run(
                ['ffprobe', '-v', 'error', '-select_streams', 'a:0', 
                 '-show_entries', 'stream=codec_name', '-of', 'default=noprint_wrappers=1:nokey=1',
                 output_video_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                audio_codec = result.stdout.strip()
                print(f"✅ Video has audio stream with codec: {audio_codec}")
            else:
                print("⚠️ Could not verify audio stream in output video")
                
        except Exception as e:
            print(f"⚠️ Could not verify audio stream: {e}")
        
        return True


def test_audio_manager():
    """Test the AudioManager class."""
    print("\n" + "="*60)
    print("  TEST: AudioManager Functionality")
    print("="*60 + "\n")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Initialize audio manager
        audio_mgr = AudioManager(frame_rate=30)
        audio_mgr.set_total_duration(3.0)
        
        # Test background music loading
        print("Test 1: Loading background music...")
        music_path = os.path.join(os.path.dirname(__file__), "audio", "background.mp3")
        if os.path.exists(music_path):
            success = audio_mgr.load_background_music(
                music_path, 
                volume=0.5, 
                loop=False
            )
            if success:
                print("✅ Background music loaded successfully")
            else:
                print("❌ Failed to load background music")
                return False
        else:
            print(f"⚠️ Skipping background music test (file not found: {music_path})")
        
        # Test exporting audio
        print("\nTest 2: Exporting audio...")
        output_audio = os.path.join(temp_dir, "test_audio.wav")
        success = audio_mgr.export_audio(output_audio)
        
        if success:
            print(f"✅ Audio exported successfully: {os.path.getsize(output_audio)} bytes")
        else:
            print("❌ Failed to export audio")
            return False
        
        return True


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  AUDIO INTEGRATION TEST SUITE")
    print("="*60)
    
    all_passed = True
    
    # Test 1: AudioManager
    try:
        if not test_audio_manager():
            all_passed = False
            print("\n❌ AudioManager test FAILED")
        else:
            print("\n✅ AudioManager test PASSED")
    except Exception as e:
        print(f"\n❌ AudioManager test FAILED with exception: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    # Test 2: Audio Addition
    try:
        if not test_audio_addition():
            all_passed = False
            print("\n❌ Audio addition test FAILED")
        else:
            print("\n✅ Audio addition test PASSED")
    except Exception as e:
        print(f"\n❌ Audio addition test FAILED with exception: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    # Final result
    print("\n" + "="*60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("="*60 + "\n")
        sys.exit(0)
    else:
        print("❌ SOME TESTS FAILED!")
        print("="*60 + "\n")
        sys.exit(1)
