# Griboo Engine - Dependencies

This document lists all dependencies required for the Griboo Engine whiteboard animation system.

## System Requirements

### Operating System
- Linux (Ubuntu 20.04+, Debian 10+)
- macOS (10.15+)
- Windows 10/11

### Python Version
- Python 3.7 or higher
- Python 3.10+ recommended

## Required Dependencies

### System Dependencies

#### FFmpeg (REQUIRED for audio support)
FFmpeg is required for adding audio to videos.

**Installation:**

Linux (Ubuntu/Debian):
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

macOS:
```bash
brew install ffmpeg
```

Windows:
- Download from https://ffmpeg.org/download.html
- Add to system PATH

**Verify Installation:**
```bash
ffmpeg -version
```

### Python Dependencies

#### Core Dependencies (Required)
```bash
pip install opencv-python numpy pillow
```

- **opencv-python** (cv2) - Image and video processing
- **numpy** - Numerical operations
- **Pillow** (PIL) - Image manipulation

#### Font Support (Required)
```bash
pip install fonttools
```

- **fonttools** - Font parsing and manipulation

#### Video Processing (Required)
```bash
pip install av
```

- **PyAV** (av) - Video encoding/decoding (H.264 support)

#### Audio Support (Required for audio features)
```bash
pip install pydub
```

- **pydub** - Audio manipulation and mixing

#### Multilingual Text Support (Optional)
```bash
pip install arabic-reshaper python-bidi
```

- **arabic-reshaper** - Arabic text reshaping
- **python-bidi** - Bidirectional text support (Arabic, Hebrew)

## Installation

### Quick Install (All Dependencies)

```bash
# System dependencies (Linux)
sudo apt-get update
sudo apt-get install ffmpeg

# Python dependencies
pip install opencv-python numpy pillow fonttools av pydub arabic-reshaper python-bidi
```

### macOS Quick Install

```bash
# System dependencies
brew install ffmpeg

# Python dependencies
pip install opencv-python numpy pillow fonttools av pydub arabic-reshaper python-bidi
```

### Windows Quick Install

1. Install FFmpeg:
   - Download from https://ffmpeg.org/download.html
   - Extract and add to system PATH

2. Install Python dependencies:
```powershell
pip install opencv-python numpy pillow fonttools av pydub arabic-reshaper python-bidi
```

## Optional Dependencies

### SVG Support
```bash
pip install cairosvg
```

- **cairosvg** - SVG to raster image conversion

### Enhanced Performance
```bash
pip install scikit-image
```

- **scikit-image** - Advanced image processing

## Verification

Run the following script to verify all dependencies are installed:

```python
#!/usr/bin/env python3
"""Verify Griboo Engine dependencies."""

import sys

def check_dependency(name, import_name=None):
    """Check if a dependency is installed."""
    if import_name is None:
        import_name = name
    
    try:
        __import__(import_name)
        print(f"✅ {name:20} - Installed")
        return True
    except ImportError:
        print(f"❌ {name:20} - NOT installed")
        return False

def check_ffmpeg():
    """Check if FFmpeg is installed."""
    import subprocess
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        if result.returncode == 0:
            print(f"✅ {'FFmpeg':20} - Installed")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    print(f"❌ {'FFmpeg':20} - NOT installed")
    return False

print("="*60)
print("  Griboo Engine - Dependency Check")
print("="*60)
print()

all_ok = True

print("System Dependencies:")
all_ok &= check_ffmpeg()
print()

print("Core Python Dependencies:")
all_ok &= check_dependency("opencv-python", "cv2")
all_ok &= check_dependency("numpy")
all_ok &= check_dependency("Pillow", "PIL")
all_ok &= check_dependency("fonttools")
all_ok &= check_dependency("PyAV", "av")
print()

print("Audio Dependencies:")
all_ok &= check_dependency("pydub")
print()

print("Optional Dependencies:")
check_dependency("arabic-reshaper")
check_dependency("python-bidi", "bidi")
check_dependency("cairosvg")
print()

print("="*60)
if all_ok:
    print("✅ All required dependencies are installed!")
else:
    print("⚠️  Some required dependencies are missing.")
    print("   See above for details.")
print("="*60)

sys.exit(0 if all_ok else 1)
```

Save this as `check_dependencies.py` and run:
```bash
python3 check_dependencies.py
```

## Troubleshooting

### FFmpeg Issues

**Problem**: FFmpeg not found

**Solution**:
- Verify installation: `ffmpeg -version`
- Check PATH environment variable
- On Windows, ensure FFmpeg is in system PATH

### OpenCV Issues

**Problem**: ImportError: libGL.so.1

**Solution** (Linux):
```bash
sudo apt-get install libgl1-mesa-glx
```

### PyAV Issues

**Problem**: Cannot find ffmpeg libraries

**Solution** (Linux):
```bash
sudo apt-get install libavformat-dev libavcodec-dev libavdevice-dev \
  libavutil-dev libswscale-dev libswresample-dev libavfilter-dev
```

### Pydub Issues

**Problem**: Audio features not working

**Solution**:
- Ensure FFmpeg is installed (pydub requires FFmpeg)
- Verify: `python3 -c "from pydub import AudioSegment; print('OK')"`

## Development Dependencies

For development and testing:

```bash
pip install pytest pytest-cov black flake8 mypy
```

- **pytest** - Testing framework
- **pytest-cov** - Code coverage
- **black** - Code formatter
- **flake8** - Linter
- **mypy** - Type checker

## Docker Support

A Dockerfile with all dependencies pre-installed:

```dockerfile
FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir \
    opencv-python \
    numpy \
    pillow \
    fonttools \
    av \
    pydub \
    arabic-reshaper \
    python-bidi

# Set working directory
WORKDIR /app

# Copy application
COPY . /app

CMD ["python3", "griboo-engine.py"]
```

Build and run:
```bash
docker build -t griboo-engine .
docker run -v $(pwd)/output:/app/output griboo-engine
```

## Minimum Requirements

### Without Audio Support
- Python 3.7+
- opencv-python
- numpy
- pillow
- fonttools
- av

### With Audio Support (Recommended)
- All of the above, plus:
- FFmpeg
- pydub

### With Full Features
- All of the above, plus:
- arabic-reshaper
- python-bidi
- cairosvg (for SVG support)

## Version Compatibility

Tested with:
- Python: 3.8, 3.9, 3.10, 3.11, 3.12
- opencv-python: 4.5+
- numpy: 1.20+
- Pillow: 8.0+
- fonttools: 4.0+
- av: 8.0+
- pydub: 0.25+
- FFmpeg: 4.0+

## Support

For dependency-related issues:
1. Check this document
2. Run `check_dependencies.py`
3. Review error messages carefully
4. Check the AUDIO_GUIDE.md for audio-specific issues
