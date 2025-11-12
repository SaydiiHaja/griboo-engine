# Audio Support Guide

## Overview

The Griboo Engine now supports comprehensive audio features for whiteboard animations, including background music, sound effects, voice-overs, and synchronized audio effects.

## Prerequisites

### Required Dependencies

Before using audio features, ensure you have the following installed:

1. **FFmpeg** - Required for adding audio to videos
   ```bash
   # Linux (Ubuntu/Debian)
   sudo apt-get install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows
   # Download from https://ffmpeg.org/download.html
   ```

2. **Python Dependencies**
   ```bash
   pip install pydub av
   ```

### Verify Installation

To verify FFmpeg is installed correctly:
```bash
ffmpeg -version
```

To verify Python dependencies:
```python
python3 -c "from pydub import AudioSegment; import av; print('✅ Audio dependencies OK')"
```

## Features

### Supported Audio Features

1. **Background Music**
   - Play background music throughout the video
   - Support for looping, volume control, fade in/out
   - Formats: MP3, WAV, OGG, etc.

2. **Sound Effects**
   - Add sound effects at specific timestamps
   - Control volume and duration
   - Multiple sound effects supported

3. **Voice-Overs/Narration**
   - Add voice narration to specific slides or timestamps
   - Full volume control
   - Support for multiple voice tracks

4. **Generated Sounds**
   - Typewriter sounds for text animations
   - Drawing/sketching sounds for path animations

## Usage

### Basic Configuration

Create an audio configuration JSON file:

```json
{
  "audio": {
    "background_music": {
      "path": "audio/background.mp3",
      "volume": 0.5,
      "loop": true,
      "fade_in": 1.0,
      "fade_out": 2.0
    },
    "sound_effects": [
      {
        "path": "audio/whoosh.mp3",
        "start_time": 2.5,
        "volume": 0.8,
        "duration": 0.5
      }
    ],
    "voice_overs": [
      {
        "path": "audio/narration.mp3",
        "start_time": 0.0,
        "volume": 1.0
      }
    ]
  },
  "slides": [
    {
      "index": 0,
      "duration": 5,
      "audio": {
        "drawing_sound": {
          "start_time": 0.0,
          "duration": 3.0,
          "volume": 0.2
        }
      },
      "layers": [
        {
          "image_path": "demo/1.jpg",
          "position": {"x": 0, "y": 0},
          "z_index": 1,
          "skip_rate": 10
        }
      ]
    }
  ]
}
```

### Using Audio in Command Line

```bash
python3 griboo-engine.py \
  --images demo/1.jpg demo/2.jpg \
  --audio-config my_audio_config.json \
  --output output_dir
```

### Using Audio Programmatically

```python
from griboo_engine import process_multiple_images

result = process_multiple_images(
    image_paths=["demo/1.jpg", "demo/2.jpg"],
    split_len=10,
    frame_rate=30,
    object_skip_rate=5,
    bg_object_skip_rate=20,
    main_img_duration=5,
    audio_config="my_audio_config.json",
    save_path_param="output"
)
```

## Configuration Options

### Background Music

```json
{
  "background_music": {
    "path": "audio/music.mp3",      // Required: Path to audio file
    "volume": 0.5,                   // Optional: 0.0 to 1.0 (default: 1.0)
    "loop": true,                    // Optional: Loop if shorter than video (default: true)
    "fade_in": 1.0,                  // Optional: Fade in duration in seconds (default: 0)
    "fade_out": 2.0                  // Optional: Fade out duration in seconds (default: 0)
  }
}
```

### Sound Effects

```json
{
  "sound_effects": [
    {
      "path": "audio/effect.wav",   // Required: Path to audio file
      "start_time": 2.5,             // Required: When to play (seconds from start)
      "volume": 0.8,                 // Optional: 0.0 to 1.0 (default: 1.0)
      "duration": 0.5                // Optional: Trim to duration (seconds)
    }
  ]
}
```

### Voice-Overs

```json
{
  "voice_overs": [
    {
      "path": "audio/narration.mp3", // Required: Path to audio file
      "start_time": 0.0,              // Required: When to play (seconds from start)
      "volume": 1.0                   // Optional: 0.0 to 1.0 (default: 1.0)
    }
  ]
}
```

### Slide-Level Audio

```json
{
  "slides": [
    {
      "index": 0,
      "audio": {
        "typewriter": {
          "start_time": 0.0,
          "num_characters": 50,
          "char_interval": 0.08,
          "volume": 0.3
        },
        "drawing_sound": {
          "start_time": 0.0,
          "duration": 3.0,
          "volume": 0.2
        },
        "sound_effects": [
          {
            "path": "audio/pop.wav",
            "start_time": 1.0,
            "volume": 0.7
          }
        ]
      }
    }
  ]
}
```

## Troubleshooting

### No Audio in Video

**Problem**: Video is created but has no audio.

**Solutions**:
1. Verify FFmpeg is installed: `ffmpeg -version`
2. Check that audio files exist and paths are correct
3. Ensure pydub is installed: `pip install pydub`
4. Check console output for error messages

### FFmpeg Not Found

**Problem**: Error message "FFmpeg is not installed!"

**Solution**: Install FFmpeg using the commands in the Prerequisites section above.

### Audio Files Not Found

**Problem**: Warning "Audio file not found: ..."

**Solution**: 
- Ensure audio file paths are relative to the working directory
- Use absolute paths if needed
- Verify file permissions

### Audio Quality Issues

**Problem**: Audio sounds distorted or low quality.

**Solution**:
- Use higher quality source audio files
- Adjust the `audio_bitrate` parameter (default: "192k")
- Try different audio codecs (default: "aac")

### Audio/Video Sync Issues

**Problem**: Audio doesn't sync with video.

**Solution**:
- Ensure `start_time` values are accurate
- Check that video duration matches expected duration
- Verify frame rate is consistent

## Examples

See the following example files in the repository:

- `examples/example_audio_config.json` - Complete audio configuration example
- `test_audio_integration.py` - Unit tests for audio features
- `test_e2e_audio.py` - End-to-end test with griboo-engine

## API Reference

### AudioManager Class

```python
from docs.audio_manager import AudioManager

# Initialize
audio_mgr = AudioManager(frame_rate=30, sample_rate=44100)

# Set video duration
audio_mgr.set_total_duration(10.0)  # 10 seconds

# Load background music
audio_mgr.load_background_music(
    music_path="audio/bg.mp3",
    volume=0.5,
    loop=True,
    fade_in=1.0,
    fade_out=2.0
)

# Add sound effect
audio_mgr.add_sound_effect(
    sound_path="audio/whoosh.mp3",
    start_time=2.5,
    volume=0.8
)

# Add voice-over
audio_mgr.add_voice_over(
    voice_path="audio/narration.mp3",
    start_time=0.0,
    volume=1.0
)

# Generate typewriter sound
audio_mgr.generate_typewriter_sound(
    start_time=0.0,
    num_characters=50,
    char_interval=0.1,
    volume=0.3
)

# Export mixed audio
audio_mgr.export_audio("output.wav", format="wav")
```

### add_audio_to_video Function

```python
from docs.audio_manager import add_audio_to_video

# Combine video with audio
success = add_audio_to_video(
    video_path="video_no_audio.mp4",
    audio_path="audio.wav",
    output_path="video_with_audio.mp4",
    audio_codec="aac",
    audio_bitrate="192k"
)
```

## Technical Details

### Audio Processing Pipeline

1. **Audio Collection**: Collect all audio sources (music, effects, voice-overs)
2. **Mixing**: Mix all audio tracks with proper timing and volume
3. **Export**: Export mixed audio to temporary WAV file
4. **Combination**: Use FFmpeg to combine video with audio
5. **Cleanup**: Remove temporary files

### Supported Audio Formats

**Input Formats** (via pydub):
- MP3
- WAV
- OGG
- FLAC
- M4A

**Output Format** (in video):
- AAC (default codec)
- MP3 (alternative)

### Performance Considerations

- Audio processing adds minimal overhead (< 5% of total time)
- Large audio files are automatically trimmed/looped as needed
- Audio mixing happens after video generation
- FFmpeg uses efficient stream copying for video

## Support

For issues or questions:
1. Check this guide's Troubleshooting section
2. Review example configurations in `examples/`
3. Run test suite: `python3 test_audio_integration.py`
4. Check console output for detailed error messages

## Version History

- **v1.0** - Initial audio support implementation
  - Background music
  - Sound effects
  - Voice-overs
  - Generated sounds (typewriter, drawing)
  - FFmpeg integration with proper error handling
