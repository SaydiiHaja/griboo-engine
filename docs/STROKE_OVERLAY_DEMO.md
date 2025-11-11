# Stroke Overlay Feature Demo

## Issue Resolution
This feature implements the request: "il faut mettre du surcouche de bordure de 1px sur les path du svg pour accentué le bordure avant de faire le path extractor"

Translation: "We need to add a 1px border overlay on SVG paths to accentuate borders before doing path extraction"

## Feature Overview

The stroke overlay feature automatically adds a 1px border to SVG paths that lack proper stroke definition, ensuring better path extraction results.

## Usage Examples

### Basic Usage (Stroke Overlay Enabled by Default)
```bash
python docs/path_extractor.py doodle/arrow.svg
```

Output:
```
📸 Analyse: doodle/arrow.svg
  Format: .svg
  Sampling: 10px, Simplification: 3.0
  ✨ Appliqué surcouche de bordure 1px sur 1 path(s)  ← NEW FEATURE
  Trouvé 1 path(s) SVG
  Extraction du path 1... (1 sous-chemins continus)
  ...
```

### Disable Stroke Overlay
```bash
python docs/path_extractor.py doodle/arrow.svg --no-stroke
```

Output:
```
📸 Analyse: doodle/arrow.svg
  Format: .svg
  Sampling: 10px, Simplification: 3.0
  Trouvé 1 path(s) SVG  ← No stroke overlay message
  ...
```

## API Usage

### Python API with Stroke Overlay
```python
from path_extractor import extract_path_points

# With stroke overlay (default)
points = extract_path_points('logo.svg', sampling_rate=10, apply_stroke=True)

# Without stroke overlay
points = extract_path_points('logo.svg', sampling_rate=10, apply_stroke=False)
```

### Direct SVG Extraction
```python
from path_extractor import extract_from_svg

# With stroke overlay
points = extract_from_svg('logo.svg', apply_stroke=True)

# Without stroke overlay
points = extract_from_svg('logo.svg', apply_stroke=False)
```

## How It Works

The `apply_stroke_overlay()` function:

1. **Iterates through all path elements** in the SVG
2. **Checks for existing stroke** attributes
3. **Adds 1px black stroke** if none exists
4. **Enhances thin strokes** (< 1px) to 1px minimum
5. **Preserves existing strokes** that are already adequate

### Code Logic
```python
def apply_stroke_overlay(root, stroke_width="1px"):
    """Apply a stroke overlay to all path elements in the SVG."""
    paths_modified = 0
    
    for elem in root.iter():
        if elem.tag.endswith('path'):
            existing_stroke = elem.get('stroke')
            
            if not existing_stroke or existing_stroke == 'none':
                # Add stroke attribute
                elem.set('stroke', '#000000')
                elem.set('stroke-width', stroke_width)
                paths_modified += 1
            else:
                # Enhance thin strokes
                existing_width = elem.get('stroke-width', '0')
                width_value = float(existing_width.replace('px', ''))
                if width_value < 1:
                    elem.set('stroke-width', stroke_width)
                    paths_modified += 1
    
    return paths_modified
```

## Benefits

1. **Better Path Extraction**: Ensures all paths have visible borders for accurate extraction
2. **Backward Compatible**: Enabled by default, existing code automatically benefits
3. **Configurable**: Can be disabled when not needed
4. **Smart Enhancement**: Only modifies paths that need it
5. **Preserves Intent**: Keeps existing stroke definitions when appropriate

## Test Results

All tests pass successfully:
- ✅ Stroke overlay application
- ✅ Stroke overlay can be disabled
- ✅ Existing strokes are preserved/enhanced
- ✅ Real SVG files processed correctly
- ✅ All existing tests still pass

## Integration

The feature is seamlessly integrated into the path extraction pipeline:

```
SVG File → Parse SVG Tree → Apply Stroke Overlay → Extract Path Points → Return Points
                                       ↑
                               (if apply_stroke=True)
```

## Conclusion

This feature successfully implements the requested 1px border overlay functionality, making SVG path extraction more robust and reliable while maintaining full backward compatibility.
