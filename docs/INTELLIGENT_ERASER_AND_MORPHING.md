# Intelligent Eraser and Layer Morphing Features

This document describes the new intelligent eraser and layer morphing features added to Griboo Engine.

## Table of Contents
- [Intelligent Eraser](#intelligent-eraser)
- [Layer Morphing](#layer-morphing)
- [Usage Examples](#usage-examples)
- [API Reference](#api-reference)

## Intelligent Eraser

The intelligent eraser provides advanced erasing capabilities with content-aware features to prevent accidental deletion of important content.

### Features

#### 1. Content Overlap Detection
Detects when content to be erased overlaps with other layers, preventing accidental deletion of important elements.

```python
from whiteboard_modules.intelligent_eraser import detect_content_overlap

# Detect overlap between target layer and other layers
overlap_mask = detect_content_overlap(target_layer, other_layers, threshold=250)
```

#### 2. Pre-Erase Suggestions
Analyzes the layer and suggests safe areas for erasing that won't affect overlapping content.

```python
from whiteboard_modules.intelligent_eraser import suggest_pre_erase

# Get suggestions for safe erasing
suggestions = suggest_pre_erase(layer, overlap_mask, min_region_size=50)

# Access suggestion data
print(f"Total erasable regions: {suggestions['total_regions']}")
print(f"Safe erase percentage: {suggestions['safe_erase_percentage']:.1f}%")

# Iterate through suggestions
for suggestion in suggestions['suggestions']:
    print(f"Region {suggestion['region_id']}: {suggestion['size']} pixels at {suggestion['center']}")
```

#### 3. Layer-Specific Erasing
Erase content only on specific target layers, leaving other layers intact.

```python
from whiteboard_modules.intelligent_eraser import apply_layer_specific_erase

# Define layers and erase coordinates
layers = [
    {'id': 'layer1', 'image': layer1_img},
    {'id': 'layer2', 'image': layer2_img},
    {'id': 'layer3', 'image': layer3_img}
]

erase_coords = [(100, 150), (200, 250), (300, 350)]

# Erase only on layer1 and layer2
updated_layers = apply_layer_specific_erase(
    layers,
    target_layer_ids=['layer1', 'layer2'],
    erase_coords=erase_coords,
    erase_radius=10
)
```

#### 4. Erase Mask Functionality
Create non-destructive erase masks that define protected and allowed regions.

```python
from whiteboard_modules.intelligent_eraser import create_erase_mask, erase_with_mask

# Create mask with protected regions
erase_mask = create_erase_mask(
    canvas_size=(1920, 1080),
    protected_regions=[(100, 100, 200, 150)],  # (x, y, width, height)
    allow_regions=None  # None = everything allowed except protected
)

# Apply erasing with mask
result = erase_with_mask(
    image=layer_img,
    erase_coords=erase_coords,
    erase_mask=erase_mask,
    erase_radius=10
)
```

#### 5. Impact Analysis
Analyze the impact of a proposed erase operation before applying it.

```python
from whiteboard_modules.intelligent_eraser import analyze_erase_impact

impact = analyze_erase_impact(layer, erase_coords, erase_radius=10)

print(f"Content loss: {impact['content_loss_percentage']:.1f}%")
print(f"Affected pixels: {impact['affected_pixels']}")
```

### Configuration Example

```json
{
  "mode": "eraser_smart",
  "eraser_config": {
    "detect_overlap": true,
    "suggest_pre_erase": true,
    "layer_specific": true,
    "target_layers": ["layer_2", "layer_3"],
    "use_erase_mask": true,
    "protected_regions": [
      {"x": 100, "y": 100, "width": 200, "height": 150}
    ]
  }
}
```

## Layer Morphing

Layer morphing creates smooth transitions between layers with customizable animation styles.

### Features

#### 1. Smooth Layer Transitions
Generate smooth transitions between two layers with various morphing styles.

```python
from whiteboard_modules.layer_morphing import morph_between_layers

# Generate 30 frames transitioning from layer1 to layer2
frames = morph_between_layers(
    layer1=start_layer,
    layer2=end_layer,
    num_frames=30,
    morph_type='crossfade'  # Options: 'blend', 'crossfade', 'dissolve'
)
```

**Morph Types:**
- `blend`: Linear blending between layers
- `crossfade`: Smooth transition with ease-in-out curve (recommended)
- `dissolve`: Pixel-by-pixel dissolve effect

#### 2. Multi-Layer Sequences
Create sequences with multiple consecutive layer transitions.

```python
from whiteboard_modules.layer_morphing import morph_layer_sequence

layers = [layer1, layer2, layer3, layer4]

# Generate complete sequence with transitions
all_frames = morph_layer_sequence(
    layers=layers,
    frames_per_transition=30,
    morph_type='crossfade',
    hold_duration=10  # Hold each layer for 10 frames before transition
)
```

#### 3. Content-Aligned Morphing
Align content by mass center for more natural transitions.

```python
from whiteboard_modules.layer_morphing import morph_with_content_alignment

frames = morph_with_content_alignment(
    layer1=layer1,
    layer2=layer2,
    num_frames=30,
    align_method='mass_center'  # Options: 'center', 'mass_center', 'none'
)
```

#### 4. Path-Based Morphing
Morph layers while moving along a defined path.

```python
from whiteboard_modules.layer_morphing import create_morph_with_path

# Define path points
path_points = [
    (100, 100),
    (500, 300),
    (900, 100)
]

frames = create_morph_with_path(
    layer1=start_layer,
    layer2=end_layer,
    num_frames=45,
    path_points=path_points
)
```

#### 5. Preview Generation
Generate preview grids to visualize morphing transitions.

```python
from whiteboard_modules.layer_morphing import get_morph_preview_grid

preview_grid = get_morph_preview_grid(
    layer1=layer1,
    layer2=layer2,
    num_previews=5  # Show 5 key frames
)
```

### Configuration Example

```json
{
  "mode": "morph",
  "morph_config": {
    "type": "crossfade",
    "frames_per_transition": 30,
    "hold_duration": 15,
    "consecutive_layers": true,
    "layer_pairs": [
      {"from": "layer_1", "to": "layer_2"},
      {"from": "layer_2", "to": "layer_3"}
    ]
  }
}
```

### Advanced Configuration with Path

```json
{
  "mode": "morph",
  "morph_config": {
    "type": "blend",
    "frames_per_transition": 45,
    "consecutive_layers": false,
    "align_content": true,
    "alignment_method": "mass_center",
    "layer_pairs": [
      {
        "from": "layer_start",
        "to": "layer_middle",
        "use_path": true,
        "path_points": [
          {"x": 500, "y": 300},
          {"x": 960, "y": 540},
          {"x": 1420, "y": 300}
        ]
      }
    ]
  }
}
```

## Usage Examples

### Example 1: Smart Erasing with Overlap Protection

```python
from whiteboard_modules.intelligent_eraser import (
    detect_content_overlap,
    suggest_pre_erase,
    erase_with_mask,
    create_erase_mask
)

# Load layers
target_layer = cv2.imread('target.png')
other_layers = [cv2.imread('layer1.png'), cv2.imread('layer2.png')]

# Detect overlaps
overlap_mask = detect_content_overlap(target_layer, other_layers)

# Get safe erase suggestions
suggestions = suggest_pre_erase(target_layer, overlap_mask)

# Create protective mask
erase_mask = create_erase_mask(
    canvas_size=(target_layer.shape[1], target_layer.shape[0]),
    protected_regions=[(100, 100, 200, 150)]
)

# Apply erasing safely
erase_coords = [(150, 150), (250, 250)]
result = erase_with_mask(target_layer, erase_coords, erase_mask)
```

### Example 2: Creating a Morphing Animation

```python
from whiteboard_modules.layer_morphing import morph_layer_sequence
import cv2

# Load layers
layers = [
    cv2.imread('frame1.png'),
    cv2.imread('frame2.png'),
    cv2.imread('frame3.png')
]

# Generate morphing sequence
frames = morph_layer_sequence(
    layers=layers,
    frames_per_transition=30,
    morph_type='crossfade',
    hold_duration=15
)

# Save as video or image sequence
for i, frame in enumerate(frames):
    cv2.imwrite(f'output_frame_{i:04d}.png', frame)
```

### Example 3: Advanced Morphing with Path

```python
from whiteboard_modules.layer_morphing import create_morph_with_path

# Define curved path
path_points = [
    (200, 200),
    (400, 400),
    (800, 400),
    (1000, 200)
]

# Create morphing animation along path
frames = create_morph_with_path(
    layer1=start_layer,
    layer2=end_layer,
    num_frames=60,
    path_points=path_points
)
```

## API Reference

### Intelligent Eraser Module

#### `detect_content_overlap(target_layer, other_layers, threshold=250)`
Detects overlapping content between layers.

**Parameters:**
- `target_layer`: Target layer (numpy array)
- `other_layers`: List of other layers to check
- `threshold`: Pixel threshold for content detection (default: 250)

**Returns:** Boolean mask indicating overlap regions

#### `suggest_pre_erase(layer, overlap_mask=None, min_region_size=50)`
Suggests safe regions for erasing.

**Returns:** Dictionary with suggestions and statistics

#### `apply_layer_specific_erase(layers, target_layer_ids, erase_coords, erase_radius=10)`
Erases only on specified layers.

**Returns:** List of updated layers

#### `create_erase_mask(canvas_size, protected_regions=None, allow_regions=None)`
Creates a binary erase mask.

**Returns:** Binary mask (255 = allowed, 0 = protected)

#### `erase_with_mask(image, erase_coords, erase_mask, erase_radius=10, erase_color=(255,255,255))`
Applies erasing respecting the mask.

**Returns:** Erased image

#### `analyze_erase_impact(layer, erase_coords, erase_radius=10, threshold=250)`
Analyzes the impact of erasing.

**Returns:** Dictionary with impact statistics

### Layer Morphing Module

#### `morph_between_layers(layer1, layer2, num_frames=30, morph_type='blend')`
Creates smooth transition between two layers.

**Returns:** List of morphed frames

#### `morph_layer_sequence(layers, frames_per_transition=30, morph_type='crossfade', hold_duration=10)`
Creates sequence with multiple transitions.

**Returns:** List of all frames

#### `morph_with_content_alignment(layer1, layer2, num_frames=30, align_method='center')`
Morphs with intelligent content alignment.

**Returns:** List of aligned morphed frames

#### `create_morph_with_path(layer1, layer2, num_frames=30, path_points=None)`
Creates morphing with path animation.

**Returns:** List of frames with morphing and movement

#### `get_morph_preview_grid(layer1, layer2, num_previews=5)`
Generates preview grid.

**Returns:** Grid image showing key frames

## Best Practices

### Intelligent Eraser
1. Always use overlap detection when working with multiple layers
2. Review pre-erase suggestions before applying erasures
3. Create protective masks for critical content
4. Analyze impact before large-scale erasures

### Layer Morphing
1. Use `crossfade` for most natural transitions
2. Set appropriate `frames_per_transition` based on desired smoothness (30-60 recommended)
3. Use `hold_duration` to give viewers time to see each state
4. Consider content alignment for layers with different positioning
5. Preview morphing with `get_morph_preview_grid` before generating full sequences

## Performance Tips

- For large images, consider downscaling before morphing and upscaling the result
- Use `blend` morph type for fastest performance
- Reduce `num_frames` for faster processing in previews
- Process layer sequences in batches for better memory management

## See Also

- [Examples directory](../examples/) for complete demo configurations
- [Tests directory](../tests/) for usage examples and validation
