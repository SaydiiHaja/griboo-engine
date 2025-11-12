#!/usr/bin/env python3
"""Verify Griboo Engine dependencies."""

import sys
import subprocess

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
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        if result.returncode == 0:
            # Extract version from output
            version_line = result.stdout.decode('utf-8').split('\n')[0]
            print(f"✅ {'FFmpeg':20} - {version_line}")
            return True
    except FileNotFoundError:
        print(f"❌ {'FFmpeg':20} - NOT installed")
        print(f"   Install: sudo apt-get install ffmpeg (Linux) or brew install ffmpeg (macOS)")
        return False
    except subprocess.TimeoutExpired:
        print(f"⚠️  {'FFmpeg':20} - Installed but check timed out")
        return True
    except Exception as e:
        print(f"⚠️  {'FFmpeg':20} - Error checking: {e}")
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
core_deps = [
    ("opencv-python", "cv2"),
    ("numpy", "numpy"),
    ("Pillow", "PIL"),
    ("fonttools", "fontTools"),
    ("PyAV", "av"),
]

for name, import_name in core_deps:
    all_ok &= check_dependency(name, import_name)
print()

print("Audio Dependencies:")
audio_ok = check_dependency("pydub")
if not audio_ok:
    print("   ⚠️  Audio features will not work without pydub")
    print("   Install: pip install pydub")
print()

print("Optional Dependencies:")
optional_deps = [
    ("arabic-reshaper", "arabic_reshaper"),
    ("python-bidi", "bidi"),
    ("cairosvg", "cairosvg"),
]

optional_ok = True
for name, import_name in optional_deps:
    if not check_dependency(name, import_name):
        optional_ok = False

if not optional_ok:
    print("   ℹ️  Optional dependencies missing. Some features may be limited.")
    print("   Install: pip install arabic-reshaper python-bidi cairosvg")
print()

print("="*60)
if all_ok and audio_ok:
    print("✅ All required dependencies are installed!")
    print("   The engine is ready to use with full audio support.")
elif all_ok:
    print("✅ All core dependencies are installed!")
    print("   ⚠️  Audio features disabled (pydub not installed)")
else:
    print("❌ Some required dependencies are missing.")
    print("   See above for details and installation commands.")
print("="*60)

sys.exit(0 if (all_ok and audio_ok) else 1)
