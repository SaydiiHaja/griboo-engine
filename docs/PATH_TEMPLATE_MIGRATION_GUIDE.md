# Path Template Migration Guide

## Overview

The whiteboard animator now supports the **path_template** system, which provides a template-based approach for managing SVG paths. This offers better scalability, reusability, and transformation capabilities compared to the direct `path_extractor` approach.

## Key Benefits

1. **Reusability**: Create a template once, reuse at different sizes and positions
2. **Performance**: Pre-extracted points load faster than SVG parsing
3. **Consistency**: Same template ensures consistent shapes across projects
4. **Transformations**: Easy scaling, positioning, and reversing without re-extracting
5. **Backward Compatible**: Existing `svg_path` configurations still work

## Migration Path

### Old Way (still works): Direct SVG extraction
```json
{
  "type": "shape",
  "svg_path": "doodle/arrow.svg",
  "svg_sampling_rate": 10,
  "svg_reverse": false,
  "width": 400,
  "height": 400,
  "position": {"x": 100, "y": 50},
  "shape_config": {
    "color": "#3498DB",
    "fill_color": "#AED6F1",
    "stroke_width": 4
  }
}
```

### New Way: Template-based approach
```json
{
  "type": "shape",
  "path_template": "templates/arrow_template.json",
  "width": 400,
  "height": 400,
  "scale_factor": 0.75,
  "position": {"x": 100, "y": 50},
  "svg_reverse": false,
  "shape_config": {
    "color": "#3498DB",
    "fill_color": "#AED6F1",
    "stroke_width": 4
  }
}
```

## Creating Templates

### Step 1: Extract from SVG
```bash
# Create a template from an SVG file
python3 path_template.py create doodle/arrow.svg templates/arrow_template.json 640 640 --sampling 10 --simplify 2.0
```

This creates a template with:
- Base dimensions: 640x640 (reference size)
- Sampling rate: 10 pixels between points
- Simplification: 2.0 (reduces points while maintaining shape)

### Step 2: Use in Configuration
```json
{
  "slides": [
    {
      "layers": [
        {
          "type": "shape",
          "path_template": "templates/arrow_template.json",
          "width": 800,
          "height": 450
        }
      ]
    }
  ]
}
```

## Template Parameters

### Required
- `path_template`: Path to the template JSON file

### Optional
- `width`: Target width (default: canvas width)
- `height`: Target height (default: canvas height)
- `scale_factor`: Manual scale factor (e.g., 0.5 = 50%, 1.5 = 150%)
- `maintain_aspect`: Keep aspect ratio (default: true)
- `center`: Center the shape (default: true)
- `position`: Position offset {x, y}
- `svg_reverse`: Reverse animation direction (default: false)

## Examples

### Example 1: Scale to 50% and position
```json
{
  "path_template": "templates/arrow_template.json",
  "width": 640,
  "height": 640,
  "scale_factor": 0.5,
  "position": {"x": 200, "y": 100}
}
```

### Example 2: Reverse animation direction
```json
{
  "path_template": "templates/arrow_template.json",
  "width": 800,
  "height": 450,
  "svg_reverse": true
}
```

### Example 3: Custom colors from template
```json
{
  "path_template": "templates/arrow_template.json",
  "width": 400,
  "height": 400,
  "shape_config": {
    "color": "#E74C3C",
    "fill_color": "#FADBD8",
    "stroke_width": 5
  }
}
```

## Template File Structure

A template file contains:
```json
{
  "_template_version": "1.0",
  "base_dimensions": {
    "width": 640,
    "height": 640
  },
  "bounds": {
    "min_x": 28.78,
    "max_x": 778.88,
    "min_y": 10.0,
    "max_y": 680.9,
    "width": 750.1,
    "height": 670.9
  },
  "path_config": [
    {"x": 28.78, "y": 10.0},
    {"x": 31.0, "y": 15.5},
    ...
    {"x": 28.78, "y": 10.0, "pen_up": true, "is_closed": true}
  ],
  "metadata": {
    "original_file": "doodle/arrow.svg",
    "colors": {
      "fill": "#3498DB",
      "stroke": "#2C3E50"
    },
    "is_closed": true
  }
}
```

## Advanced Usage

### Get path_config programmatically
```python
from path_template import get_path_config_from_template

# Load and scale template
points = get_path_config_from_template(
    'templates/arrow_template.json',
    width=800,
    height=450,
    scale_factor=0.75,
    position=(100, 50),
    reverse=False
)

# Use points in your layer config
layer_config = {
    "type": "shape",
    "path_config": points,
    "shape_config": {...}
}
```

### Apply transformations
```python
from path_template import PathConfigTemplate

# Load template
template = PathConfigTemplate.load('templates/arrow_template.json')

# Apply rotation
rotated = template.transform('rotate', angle_degrees=45)

# Apply wave distortion
waved = template.transform('wave', amplitude=20, frequency=0.02)

# Fit to specific bounds
fitted = template.transform('fit_to_bounds', x=100, y=50, width=400, height=300)
```

## Performance Tips

1. **Create templates once**: Generate templates during setup, not runtime
2. **Cache templates**: Load the same template multiple times without re-extraction
3. **Use appropriate sampling**: Lower sampling rate = fewer points = faster rendering
4. **Simplification**: Use RDP simplification to reduce point count

## Troubleshooting

### Template not found
```
⚠️ Fichier template introuvable: templates/arrow_template.json
```
**Solution**: Check the path is correct. Use absolute paths or paths relative to the project root.

### Colors not loading
**Solution**: Make sure the original SVG had fill/stroke colors, or specify them in `shape_config`.

### Shape appears distorted
**Solution**: Set `maintain_aspect: true` to preserve the original aspect ratio.

### Animation in wrong direction
**Solution**: Use `svg_reverse: true` to reverse the animation direction.

## Backward Compatibility

All existing configurations using `svg_path` continue to work without changes. The system automatically detects which approach to use:

- If `path_template` is specified → Use template system
- If `svg_path` is specified → Use path_extractor (legacy)
- Priority: `path_template` > `svg_path`

## Future Enhancements

Planned features:
- Template library with common shapes
- Web-based template creator
- Animation presets in templates
- Multi-path templates for complex shapes

## Questions?

For issues or questions about the path_template system, please:
1. Check the examples in `examples/` directory
2. Run the integration test: `python3 test_path_template_integration.py`
3. Review path_template.py documentation with `python3 path_template.py --help`

---

**Last Updated**: November 9, 2025
**Version**: 1.0
