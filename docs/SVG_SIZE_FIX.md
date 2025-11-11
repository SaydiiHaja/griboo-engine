# SVG Shape Size Scaling Fix

## Problem

SVG shapes rendered very small compared to the editor preview when using the `width` and `height` parameters.

### Root Cause

When SVG files are extracted for shape rendering, the points are extracted in the **native SVG coordinate system** (e.g., 0-100 range for a 100x100 pixel SVG). However, when a layer specifies `width` and `height` (as editors do), these dimensions represent the desired size of the shape on the canvas.

Previously, the code only scaled the position offset, but NOT the actual SVG points themselves. This caused shapes to render at their native SVG size, which is typically much smaller than intended.

### Example Issue

```json
{
  "type": "shape",
  "svg_path": "shape.svg",
  "width": 397.87,
  "height": 397.87,
  "position": {
    "x": 216.70,
    "y": 30.72
  },
  "source_width": 800,
  "source_height": 450
}
```

If the SVG file has native coordinates in a 0-100 range, the shape would render at approximately 100x100 pixels instead of the intended 397x397 pixels.

## Solution

The fix adds proper SVG point scaling to match the layer's `width` and `height` dimensions:

1. **Calculate SVG bounding box**: Determine the min/max coordinates of all extracted points
2. **Calculate scale factors**: `svg_scale_x = layer_width / svg_width`
3. **Scale points**: Transform each point: `scaled_x = (x - svg_min_x) * svg_scale_x`
4. **Apply position offset**: After scaling, apply the position offset (which is separately scaled for source-to-target resolution)

### Code Changes

In `whiteboard_animator.py`, after SVG point extraction (around line 4631):

```python
# Scale SVG points to match layer width/height if specified
layer_width = layer.get('width', None)
layer_height = layer.get('height', None)

if layer_width is not None and layer_height is not None and len(points) > 0:
    # Calculate bounding box of extracted SVG points
    xs = [p['x'] for p in points]
    ys = [p['y'] for p in points]
    svg_min_x, svg_max_x = min(xs), max(xs)
    svg_min_y, svg_max_y = min(ys), max(ys)
    svg_width = svg_max_x - svg_min_x
    svg_height = svg_max_y - svg_min_y
    
    # Prevent division by zero
    if svg_width > 0 and svg_height > 0:
        # Calculate scale factors to fit layer dimensions
        svg_scale_x = layer_width / svg_width
        svg_scale_y = layer_height / svg_height
        
        # Scale and translate points to fit target dimensions
        points = [{**p, 
                  'x': (p['x'] - svg_min_x) * svg_scale_x,
                  'y': (p['y'] - svg_min_y) * svg_scale_y} 
                 for p in points]
```

## Testing

Comprehensive test suite added in `test_svg_shape_size_fix.py`:

- ✅ Basic SVG bounding box to layer dimensions scaling
- ✅ SVG scaling with position offset
- ✅ Code implementation verification
- ✅ Edge cases (square, rectangular, offset origin, degenerate cases)

Run tests:
```bash
python3 test_svg_shape_size_fix.py
python3 test_shape_position_fix.py  # Existing tests still pass
```

## Usage Example

See `examples/shape_svg_with_size.json` for a demonstration of SVG shapes with explicit dimensions.

### Before Fix
```
SVG (100x100) → Rendered at ~100x100 pixels (too small!)
```

### After Fix
```
SVG (100x100) + width:400, height:400 → Rendered at 400x400 pixels (correct!)
```

## Impact

- ✅ SVG shapes now render at the correct size matching editor preview
- ✅ Backward compatible: Shapes without width/height continue to work as before
- ✅ Position offset still works correctly
- ✅ All existing tests pass

## Related Files

- `whiteboard_animator.py`: Main fix implementation
- `test_svg_shape_size_fix.py`: Comprehensive test suite
- `examples/shape_svg_with_size.json`: Usage example
