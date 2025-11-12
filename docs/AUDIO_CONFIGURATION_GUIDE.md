# Audio Configuration Guide

## Overview

The Griboo Engine now supports three levels of audio configuration:
1. **Global Audio** - Background music, global sound effects, and voice-overs
2. **Slide-Level Audio** - Voice-over narration specific to each slide
3. **Layer-Level Audio** - Sound effects synchronized with specific layers

## Audio Configuration Levels

### 1. Global Audio (Root Level)

Global audio applies to the entire video and is configured at the root level of your JSON configuration.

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
        "path": "audio/whoosh.wav",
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
  }
}
```

**Supported Global Audio Types:**
- `background_music` - Loops throughout the video
- `sound_effects` - Timed sound effects with absolute timestamps
- `voice_overs` - Narration tracks with absolute timestamps

### 2. Slide-Level Audio (Recommended for Narration)

Slide-level audio is tied to specific slides and starts when the slide begins. This is the **recommended approach for voice-over narration**.

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 5,
      "audio": {
        "file_path": "audio/slide1_narration.mp3",
        "volume": 0.8,
        "loop": false
      },
      "layers": [...]
    },
    {
      "index": 1,
      "duration": 5,
      "audio": {
        "typewriter": {
          "start_time": 0.0,
          "num_characters": 20,
          "char_interval": 0.1,
          "volume": 0.3
        }
      }
    }
  ]
}
```

**Slide Audio Format Options:**

**Simple File Path Format** (Recommended for voice-over):
```json
{
  "audio": {
    "file_path": "audio/slide_voiceover.mp3",
    "volume": 0.8,
    "loop": false
  }
}
```

**Alternative Formats:**
```json
{
  "audio": {
    "voice_overs": [
      {
        "path": "audio/narration.mp3",
        "start_time": 0.0,
        "volume": 1.0
      }
    ],
    "typewriter": {
      "start_time": 1.0,
      "num_characters": 20,
      "char_interval": 0.1,
      "volume": 0.3
    },
    "drawing_sound": {
      "start_time": 0.0,
      "duration": 3.0,
      "volume": 0.2
    }
  }
}
```

### 3. Layer-Level Audio (For Sound Effects)

Layer-level audio is synchronized with specific layers in a slide. Perfect for sound effects that should play when a particular element appears.

```json
{
  "slides": [
    {
      "index": 0,
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Hello World"
          },
          "audio": {
            "sound_effects": [
              {
                "path": "audio/text_pop.wav",
                "start_time": 0.5,
                "volume": 0.7,
                "duration": 0.3
              }
            ]
          }
        },
        {
          "type": "shape",
          "audio": {
            "sound_effects": [
              {
                "path": "audio/swoosh.wav",
                "start_time": 1.0,
                "volume": 0.6
              }
            ]
          }
        }
      ]
    }
  ]
}
```

## Complete Example

Here's a complete example combining all three audio levels:

```json
{
  "scene_width": 1920,
  "scene_height": 1080,
  "background": "#FFFFFF",
  "audio": {
    "background_music": {
      "path": "audio/background_music.mp3",
      "volume": 0.3,
      "loop": true,
      "fade_in": 1.0,
      "fade_out": 2.0
    }
  },
  "slides": [
    {
      "index": 0,
      "duration": 5,
      "audio": {
        "file_path": "audio/intro_narration.mp3",
        "volume": 0.8,
        "loop": false
      },
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Welcome to our presentation",
            "font": "Arial",
            "size": 48
          },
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
    },
    {
      "index": 1,
      "duration": 5,
      "audio": {
        "file_path": "audio/slide2_narration.mp3",
        "volume": 0.8,
        "loop": false
      },
      "layers": [
        {
          "type": "text",
          "text_config": {
            "text": "Key Features",
            "font": "Arial",
            "size": 48
          },
          "position": {"x": 960, "y": 540},
          "audio": {
            "sound_effects": [
              {
                "path": "audio/highlight.wav",
                "start_time": 1.0,
                "volume": 0.6
              }
            ]
          }
        }
      ]
    }
  ]
}
```

## Audio File Paths

Audio file paths can be:
- **Absolute paths**: `/path/to/audio/file.mp3`
- **Relative paths**: `audio/file.mp3` (relative to the project root)

**Note:** Blob URLs (e.g., `blob:http://localhost:5173/...`) are not supported and will be skipped with a warning. Use actual file paths instead.

## Audio Timing

### Slide-Level Audio Timing
- Slide audio starts at the beginning of the slide
- The `start_time` parameter in slide audio is relative to the slide start
- Example: `"start_time": 0.5` means 0.5 seconds after the slide begins

### Layer-Level Audio Timing
- Layer audio timing is also relative to the slide start
- The `start_time` parameter in layer audio is relative to when the slide begins
- Use this to synchronize sound effects with layer animations

### Global Audio Timing
- Global audio uses absolute timestamps from the video start
- Example: `"start_time": 10.0` means 10 seconds from the beginning of the video

## Audio Parameters

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` or `file_path` | string | required | Path to the audio file |
| `volume` | float | 1.0 | Volume multiplier (0.0 to 1.0+) |
| `start_time` | float | 0.0 | When to start playing (seconds) |
| `duration` | float | null | Optional duration to trim/extend audio |
| `loop` | boolean | false | Whether to loop the audio |

### Background Music Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | string | required | Path to music file |
| `volume` | float | 1.0 | Volume level |
| `loop` | boolean | true | Loop the music |
| `fade_in` | float | 0 | Fade in duration (seconds) |
| `fade_out` | float | 0 | Fade out duration (seconds) |

### Generated Audio (Typewriter, Drawing)

**Typewriter Sound:**
```json
{
  "typewriter": {
    "start_time": 0.0,
    "num_characters": 20,
    "char_interval": 0.1,
    "volume": 0.3
  }
}
```

**Drawing Sound:**
```json
{
  "drawing_sound": {
    "start_time": 0.0,
    "duration": 3.0,
    "volume": 0.2
  }
}
```

## Best Practices

1. **Use Slide-Level Audio for Narration**: This ensures voice-over is automatically synchronized with slides
   
2. **Use Layer-Level Audio for Effects**: Synchronize sound effects with specific visual elements

3. **Use Global Audio for Background**: Background music and ambient sounds should be global

4. **Volume Balancing**:
   - Background music: 0.3 - 0.5
   - Voice-over: 0.7 - 1.0
   - Sound effects: 0.5 - 0.7

5. **File Formats**: MP3 for music/voice, WAV for short sound effects

6. **Avoid Blob URLs**: Always use actual file paths, not blob URLs from browser uploads

## Migration from Old Format

If you have existing configs with global `audio` only, they will continue to work. To migrate to slide-level audio:

**Old Format:**
```json
{
  "audio": {
    "voice_overs": [
      {
        "path": "audio/narration.mp3",
        "start_time": 0.0,
        "volume": 1.0
      }
    ]
  }
}
```

**New Format (Recommended):**
```json
{
  "slides": [
    {
      "index": 0,
      "audio": {
        "file_path": "audio/narration.mp3",
        "volume": 1.0,
        "loop": false
      }
    }
  ]
}
```

## Troubleshooting

### Audio Not Playing
1. Check that audio files exist at the specified paths
2. Verify audio file formats are supported (MP3, WAV, OGG)
3. Ensure `pydub` is installed: `pip install pydub`
4. Ensure FFmpeg is installed and in PATH

### Blob URL Warning
If you see: `⚠️ Skipping blob URL audio (not supported)`
- This means you're using a browser blob URL which cannot be accessed from the file system
- Save the audio file locally and use a file path instead

### Volume Too Low/High
- Adjust the `volume` parameter (0.0 to 1.0 recommended, but can go higher)
- Balance background music (lower) vs voice-over (higher)

### Timing Issues
- For slide audio, use relative timing (from slide start)
- For global audio, use absolute timing (from video start)
- Check that slide durations are set correctly

## Dependencies

Required packages:
```bash
pip install pydub
```

Required system dependencies:
- FFmpeg (for audio/video encoding)

Install FFmpeg:
- **Ubuntu/Debian**: `sudo apt-get install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: Download from https://ffmpeg.org/

## Examples

See the `examples/` directory for complete working examples:
- `example_audio_config.json` - Basic audio configuration
- `tests/test_audio_slides_layers.json` - Advanced slide and layer audio

## API Reference

### Functions

**`process_audio_config(audio_config, audio_manager, current_time=0.0)`**
- Processes audio configuration and adds to audio manager
- Supports all audio types including simple file_path format
- Gracefully handles blob URLs

**`process_slide_audio(slide_config, audio_manager, slide_start_time=0.0)`**
- Processes slide-level and layer-level audio
- Automatically processes audio for all layers in the slide
- Handles relative timing based on slide start

**`AudioManager`**
- Main audio management class
- Methods: `load_background_music()`, `add_sound_effect()`, `add_voice_over()`, `mix_audio()`, `export_audio()`
