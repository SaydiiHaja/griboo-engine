# Audio Files Documentation

This directory contains audio files used in the griboo-engine examples and demonstrations.

## File List

### Voice-Over Files (MP3)
These files provide narration or commentary for different slides:

- `slide1_voiceover.mp3` (47.8 KB) - Voice-over for Slide 1
- `slide2_narration.mp3` (63.7 KB) - Narration for Slide 2
- `slide4_explanation.mp3` (79.2 KB) - Explanation for Slide 4
- `final_message.mp3` (55.6 KB) - Final message voice-over

### Sound Effects (WAV)
Short sound effects for various animations:

#### Text Effects
- `text_pop.wav` (25.9 KB) - Pop sound when text appears
- `text_appear.wav` (25.9 KB) - Sound for text appearance animations
- `typing_start.wav` (43.1 KB) - Sound at start of typing animation
- `typing_end.wav` (34.5 KB) - Sound at end of typing animation

#### Drawing/Animation Effects
- `pencil_start.wav` (51.7 KB) - Sound when pencil drawing starts
- `pencil_finish.wav` (68.9 KB) - Sound when pencil drawing finishes
- `swoosh.wav` (43.1 KB) - Swoosh/movement sound effect
- `title_whoosh.wav` (51.7 KB) - Whoosh sound for title appearance
- `subtitle_appear.wav` (34.5 KB) - Sound when subtitle appears

#### UI/Interaction Effects
- `bullet_1.wav` (17.3 KB) - Sound for first bullet point
- `bullet_2.wav` (17.3 KB) - Sound for second bullet point
- `bullet_3.wav` (17.3 KB) - Sound for third bullet point
- `impact_1.wav` (34.5 KB) - First impact sound
- `impact_2.wav` (34.5 KB) - Second impact sound
- `final_ding.wav` (68.9 KB) - Bell/ding sound for completion
- `celebration.wav` (129.2 KB) - Celebration/success jingle
- `magic_sparkle.wav` (51.7 KB) - Magical sparkle sound effect

#### General Effects
- `whoosh.wav` (43.1 KB) - General whoosh sound effect

### Background Music (MP3)
Looping background music for videos:

- `soft_background.mp3` (157.2 KB) - Soft, gentle background music (10 seconds loop)
- `background.mp3` (1001.6 KB) - Main background music track

## Usage

These audio files are referenced in example configurations such as:
- `examples/text_audio_complete_example.json`
- `examples/minimal_audio_example.py`

### Example Configuration

```json
{
  "audio": {
    "background_music": {
      "path": "audio/soft_background.mp3",
      "volume": 0.3,
      "loop": true
    },
    "sound_effects": [
      {
        "path": "audio/text_pop.wav",
        "start_time": 0.5,
        "volume": 0.7
      }
    ]
  }
}
```

## Generation

These audio files were generated using the `generate_audio_files.py` script, which uses pydub and audio synthesis to create appropriate placeholder sounds for demonstrations.

## Testing

To verify all audio files are present and working:

```bash
python3 test_all_audio_files.py
```

This will:
1. Check that all required audio files exist
2. Test loading each file with the AudioManager
3. Verify the audio system is working correctly

## Requirements

To use audio features, ensure you have:
- FFmpeg installed
- Python packages: `pydub`, `av`

See `AUDIO_GUIDE.md` for detailed installation instructions.
