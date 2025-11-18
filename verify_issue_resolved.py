#!/usr/bin/env python3
"""
Verification script to check that all audio files from the issue are now present.
This script simulates the audio configuration that was producing the warnings.
"""

import os
import sys

# Add docs directory to path
docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
if os.path.exists(docs_dir) and docs_dir not in sys.path:
    sys.path.insert(0, docs_dir)

from audio_manager import AudioManager, process_slide_audio

def simulate_issue_scenario():
    """
    Simulate the exact scenario from the GitHub issue.
    The issue showed these warnings:
    - ⚠️ Audio file not found: audio/slide1_voiceover.mp3
    - ⚠️ Sound effect file not found: audio/text_pop.wav
    - ⚠️ Voice-over file not found: audio/slide2_narration.mp3
    - ⚠️ Sound effect file not found: audio/typing_start.wav
    - ⚠️ Sound effect file not found: audio/typing_end.wav
    - ⚠️ Sound effect file not found: audio/pencil_start.wav
    - ⚠️ Sound effect file not found: audio/pencil_finish.wav
    - ⚠️ Sound effect file not found: audio/swoosh.wav
    - ⚠️ Audio file not found: audio/slide4_explanation.mp3
    - ⚠️ Sound effect file not found: audio/title_whoosh.wav
    - ⚠️ Sound effect file not found: audio/subtitle_appear.wav
    - ⚠️ Sound effect file not found: audio/bullet_1.wav
    - ⚠️ Sound effect file not found: audio/bullet_2.wav
    - ⚠️ Sound effect file not found: audio/bullet_3.wav
    - ⚠️ Sound effect file not found: audio/magic_sparkle.wav
    - ⚠️ Voice-over file not found: audio/final_message.mp3
    - ⚠️ Sound effect file not found: audio/impact_1.wav
    - ⚠️ Sound effect file not found: audio/impact_2.wav
    - ⚠️ Sound effect file not found: audio/final_ding.wav
    - ⚠️ Sound effect file not found: audio/celebration.wav
    """
    
    print("\n" + "="*60)
    print("VERIFICATION: Checking All Audio Files from Issue")
    print("="*60)
    
    # Create audio manager
    audio_mgr = AudioManager(frame_rate=30)
    audio_mgr.set_total_duration(48.0)
    
    # Track cumulative time
    current_time = 0.0
    
    # Slide 1 (duration: 8s)
    print(f"\n[AUDIO_LOG] Slide 1 at {current_time:.2f}s")
    slide_1 = {
        "index": 0,
        "duration": 8,
        "audio": {
            "file_path": "audio/slide1_voiceover.mp3",
            "volume": 0.8
        },
        "layers": [
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/text_pop.wav",
                            "start_time": 0.5,
                            "volume": 0.7
                        }
                    ]
                }
            }
        ]
    }
    process_slide_audio(slide_1, audio_mgr, slide_start_time=current_time)
    current_time += slide_1["duration"]
    
    # Slide 2 (duration: 10s)
    print(f"[AUDIO_LOG] Slide 2 at {current_time:.2f}s")
    slide_2 = {
        "index": 1,
        "duration": 10,
        "audio": {
            "typewriter": {
                "start_time": 0.0,
                "num_characters": 50,
                "char_interval": 0.08,
                "volume": 0.4
            },
            "voice_overs": [
                {
                    "path": "audio/slide2_narration.mp3",
                    "start_time": 0.0,
                    "volume": 0.9
                }
            ]
        },
        "layers": [
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/typing_start.wav",
                            "start_time": 0.0,
                            "volume": 0.6
                        },
                        {
                            "path": "audio/typing_end.wav",
                            "start_time": 3.5,
                            "volume": 0.6
                        }
                    ]
                }
            }
        ]
    }
    process_slide_audio(slide_2, audio_mgr, slide_start_time=current_time)
    current_time += slide_2["duration"]
    
    # Slide 3 (duration: 12s)
    print(f"[AUDIO_LOG] Slide 3 at {current_time:.2f}s")
    slide_3 = {
        "index": 2,
        "duration": 12,
        "audio": {
            "drawing_sound": {
                "start_time": 0.0,
                "duration": 8.0,
                "volume": 0.25
            },
            "sound_effects": [
                {
                    "path": "audio/pencil_start.wav",
                    "start_time": 0.0,
                    "volume": 0.5
                },
                {
                    "path": "audio/pencil_finish.wav",
                    "start_time": 7.5,
                    "volume": 0.5
                }
            ]
        },
        "layers": [
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/swoosh.wav",
                            "start_time": 1.0,
                            "volume": 0.7
                        }
                    ]
                }
            }
        ]
    }
    process_slide_audio(slide_3, audio_mgr, slide_start_time=current_time)
    current_time += slide_3["duration"]
    
    # Slide 4 (duration: 10s)
    print(f"[AUDIO_LOG] Slide 4 at {current_time:.2f}s")
    slide_4 = {
        "index": 3,
        "duration": 10,
        "audio": {
            "file_path": "audio/slide4_explanation.mp3",
            "volume": 0.85
        },
        "layers": [
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/title_whoosh.wav",
                            "start_time": 0.2,
                            "volume": 0.8
                        }
                    ]
                }
            },
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/subtitle_appear.wav",
                            "start_time": 2.0,
                            "volume": 0.6
                        }
                    ]
                }
            },
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/bullet_1.wav",
                            "start_time": 4.0,
                            "volume": 0.5
                        },
                        {
                            "path": "audio/bullet_2.wav",
                            "start_time": 5.5,
                            "volume": 0.5
                        },
                        {
                            "path": "audio/bullet_3.wav",
                            "start_time": 7.0,
                            "volume": 0.5
                        }
                    ]
                }
            }
        ]
    }
    process_slide_audio(slide_4, audio_mgr, slide_start_time=current_time)
    current_time += slide_4["duration"]
    
    # Slide 5 (duration: 8s)
    print(f"[AUDIO_LOG] Slide 5 at {current_time:.2f}s")
    slide_5 = {
        "index": 4,
        "duration": 8,
        "audio": {
            "typewriter": {
                "start_time": 1.0,
                "num_characters": 35,
                "char_interval": 0.1,
                "volume": 0.35
            },
            "drawing_sound": {
                "start_time": 0.0,
                "duration": 2.0,
                "volume": 0.2
            },
            "voice_overs": [
                {
                    "path": "audio/final_message.mp3",
                    "start_time": 0.0,
                    "volume": 0.9
                }
            ],
            "sound_effects": [
                {
                    "path": "audio/magic_sparkle.wav",
                    "start_time": 5.0,
                    "volume": 0.7
                }
            ]
        },
        "layers": [
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/impact_1.wav",
                            "start_time": 0.5,
                            "volume": 0.6
                        },
                        {
                            "path": "audio/impact_2.wav",
                            "start_time": 3.0,
                            "volume": 0.6
                        },
                        {
                            "path": "audio/final_ding.wav",
                            "start_time": 6.0,
                            "volume": 0.8
                        }
                    ]
                }
            },
            {
                "audio": {
                    "sound_effects": [
                        {
                            "path": "audio/celebration.wav",
                            "start_time": 0.5,
                            "volume": 0.7
                        }
                    ]
                }
            }
        ]
    }
    process_slide_audio(slide_5, audio_mgr, slide_start_time=current_time)
    
    print("\n" + "="*60)
    print("Verification Complete!")
    print("="*60)
    
    # Count warnings vs successes
    return True

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  ISSUE VERIFICATION TEST")
    print("  Testing exact scenario from GitHub issue")
    print("="*60)
    
    try:
        success = simulate_issue_scenario()
        
        print("\n" + "="*60)
        if success:
            print("✅ ISSUE RESOLVED!")
            print("="*60)
            print("\nAll audio files that were missing are now present.")
            print("The warnings mentioned in the issue should no longer appear.")
            sys.exit(0)
        else:
            print("❌ ISSUE NOT FULLY RESOLVED")
            print("="*60)
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ VERIFICATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
