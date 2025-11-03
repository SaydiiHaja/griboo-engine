# Curved and Circular Arrows Guide

## Overview

Whiteboard-It now supports **curved arrows** and **circular refresh arrows** in addition to the existing straight arrows. These new arrow types enable you to create more dynamic and visually appealing diagrams, flowcharts, and animations.

## Features

### 1. Curved Arrows 🎨

Curved arrows use **quadratic Bezier curves** to create smooth, curved paths between two points.

**Key Features:**
- Smooth curved path from start to end
- Automatic or manual control point positioning
- Customizable curve direction
- Progressive animation support
- Full color and styling control

### 2. Circular Arrows 🔄

Circular arrows create refresh/reload icon patterns with multiple curved arrows arranged in a circle.

**Key Features:**
- Multiple arrows in circular pattern
- Configurable number of arrows (2, 3, 4, etc.)
- Adjustable arc angles and gaps
- Clockwise or counter-clockwise direction
- Perfect for loading indicators and refresh buttons

## Usage

### Curved Arrow Configuration

To create a curved arrow, set `arrow_type: "curved"` in your shape configuration:

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "curved",
    "start": [200, 400],
    "end": [800, 400],
    "color": "#E74C3C",
    "fill_color": "#F1948A",
    "stroke_width": 5,
    "arrow_size": 40,
    "curve_offset": 0.4,
    "curve_direction": "auto"
  },
  "z_index": 1,
  "skip_rate": 8,
  "mode": "draw"
}
```

#### Curved Arrow Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `arrow_type` | string | `"straight"` | Set to `"curved"` for curved arrows |
| `start` | [x, y] | Required | Starting point of the arrow |
| `end` | [x, y] | Required | Ending point of the arrow |
| `control_point` | [x, y] | Auto | Explicit Bezier control point (overrides auto) |
| `curve_offset` | float | 0.3 | Curve intensity (0.0 = straight, higher = more curved) |
| `curve_direction` | string | `"auto"` | Direction: `"auto"`, `"up"`, `"down"`, `"left"`, `"right"` |
| `color` | string/RGB | `"#000000"` | Arrow line color |
| `fill_color` | string/RGB | null | Arrow head fill color |
| `stroke_width` | int | 2 | Line thickness in pixels |
| `arrow_size` | int | 20 | Arrow head size |

#### Curve Direction Options

- **`"auto"`** - Automatically curves perpendicular to the arrow direction
- **`"up"`** - Curves upward (negative Y direction)
- **`"down"`** - Curves downward (positive Y direction)
- **`"left"`** - Curves to the left (negative X direction)
- **`"right"`** - Curves to the right (positive X direction)

### Circular Arrow Configuration

To create a circular refresh arrow, set `arrow_type: "circular"`:

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "circular",
    "position": {"x": 640, "y": 380},
    "size": 150,
    "color": "#3498DB",
    "fill_color": "#85C1E9",
    "stroke_width": 6,
    "arrow_size": 35,
    "num_arrows": 3,
    "arc_angle": 100,
    "gap_angle": 20,
    "clockwise": true
  },
  "z_index": 1,
  "skip_rate": 8,
  "mode": "draw"
}
```

#### Circular Arrow Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `arrow_type` | string | `"straight"` | Set to `"circular"` for circular arrows |
| `position` | {x, y} | Required | Center position of the circular pattern |
| `size` | int | 100 | Radius of the circular pattern |
| `num_arrows` | int | 3 | Number of arrows in the circle |
| `arc_angle` | int | 100 | Arc span in degrees for each arrow |
| `gap_angle` | int | 20 | Gap between arrows in degrees |
| `clockwise` | bool | true | Direction of arrows (true = clockwise) |
| `color` | string/RGB | `"#000000"` | Arrow line color |
| `fill_color` | string/RGB | null | Arrow head fill color |
| `stroke_width` | int | 2 | Line thickness in pixels |
| `arrow_size` | int | 20 | Arrow head size |

## Examples

### Example 1: Simple Curved Arrow

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 8,
      "layers": [
        {
          "type": "shape",
          "shape_config": {
            "shape": "arrow",
            "arrow_type": "curved",
            "start": [300, 400],
            "end": [900, 400],
            "color": "#E74C3C",
            "fill_color": "#F1948A",
            "stroke_width": 5,
            "arrow_size": 40,
            "curve_offset": 0.5
          },
          "z_index": 1,
          "mode": "draw"
        }
      ]
    }
  ]
}
```

### Example 2: Curved Arrow with Specific Direction

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "curved",
    "start": [200, 300],
    "end": [800, 500],
    "curve_direction": "up",
    "curve_offset": 0.4,
    "color": "#3498DB",
    "stroke_width": 4
  }
}
```

### Example 3: Standard 3-Arrow Refresh Icon

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "circular",
    "position": {"x": 640, "y": 360},
    "size": 150,
    "num_arrows": 3,
    "arc_angle": 100,
    "gap_angle": 20,
    "color": "#27AE60",
    "fill_color": "#82E0AA",
    "stroke_width": 6,
    "arrow_size": 35
  }
}
```

### Example 4: Custom 4-Arrow Pattern

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "circular",
    "position": {"x": 500, "y": 400},
    "size": 120,
    "num_arrows": 4,
    "arc_angle": 70,
    "gap_angle": 20,
    "clockwise": true,
    "color": "#9B59B6",
    "fill_color": "#D7BDE2",
    "stroke_width": 5
  }
}
```

### Example 5: Counter-Clockwise Circular Arrow

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "circular",
    "position": {"x": 640, "y": 360},
    "size": 130,
    "num_arrows": 3,
    "clockwise": false,
    "color": "#E67E22",
    "fill_color": "#F8C471"
  }
}
```

## Use Cases

### Curved Arrows
- **Process flows** - Show non-linear connections between steps
- **Feedback loops** - Illustrate iterative processes
- **Relationships** - Connect related elements with curved lines
- **Navigation** - Show directional movement with style
- **Diagrams** - Create more organic-looking flowcharts

### Circular Arrows
- **Refresh/Reload indicators** - Standard UI element
- **Cycle representations** - Show cyclical processes
- **Loading animations** - Progress indicators
- **Continuous processes** - Illustrate never-ending loops
- **Synchronization icons** - Represent syncing actions

## Tips and Best Practices

### For Curved Arrows

1. **Curve Offset**: Start with 0.3-0.4 for subtle curves, use 0.5-0.8 for dramatic curves
2. **Direction**: Use `"auto"` for most cases, override only when needed
3. **Control Points**: Use explicit `control_point` for precise curve control
4. **Colors**: Match curve color with your design theme
5. **Animation**: Curved arrows animate smoothly with `mode: "draw"`

### For Circular Arrows

1. **Standard Refresh**: Use 3 arrows with 100° arc and 20° gap
2. **Loading Indicators**: Combine with rotation or animation effects
3. **Size**: Typically 100-200px radius for icons
4. **Arrow Count**: 2-4 arrows work best (avoid 5+)
5. **Gaps**: Keep gap_angle between 10-30° for visual balance

## Animation Modes

Both curved and circular arrows support all standard animation modes:

- **`draw`** - Progressive drawing animation (default)
- **`erase`** - Erasing effect
- **`static`** - Instant appearance
- **`flood_fill`** - Fill animation (for filled arrows)

```json
{
  "type": "shape",
  "shape_config": {
    "shape": "arrow",
    "arrow_type": "curved",
    "start": [200, 400],
    "end": [800, 400]
  },
  "mode": "draw",
  "skip_rate": 8
}
```

## Running Examples

The repository includes complete example configurations:

```bash
# Curved arrow demo
python whiteboard_animator.py --config examples/curved_arrow_demo.json --split-len 15

# Circular arrow demo
python whiteboard_animator.py --config examples/circular_arrow_demo.json --split-len 15
```

## Combining with Other Elements

Curved and circular arrows work seamlessly with other whiteboard elements:

```json
{
  "slides": [
    {
      "index": 0,
      "duration": 10,
      "layers": [
        {
          "type": "shape",
          "shape_config": {
            "shape": "rectangle",
            "position": {"x": 300, "y": 400},
            "width": 200,
            "height": 100
          }
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "arrow",
            "arrow_type": "curved",
            "start": [500, 400],
            "end": [700, 400],
            "curve_direction": "up"
          }
        },
        {
          "type": "shape",
          "shape_config": {
            "shape": "circle",
            "position": {"x": 900, "y": 400},
            "size": 50
          }
        }
      ]
    }
  ]
}
```

## Technical Details

### Bezier Curve Implementation

Curved arrows use **quadratic Bezier curves** with the formula:
```
B(t) = (1-t)²P₀ + 2(1-t)tP₁ + t²P₂
```

Where:
- P₀ = start point
- P₁ = control point
- P₂ = end point
- t = parameter from 0 to 1

### Arc Calculation

Circular arrows generate arc points using:
```
x = center_x + radius × cos(angle)
y = center_y + radius × sin(angle)
```

## Troubleshooting

### Curved Arrow Not Appearing
- Check `arrow_type: "curved"` is set
- Verify `start` and `end` points are valid
- Ensure points are within canvas bounds

### Circular Arrow Off-Center
- Verify `position` coordinates
- Check `size` (radius) fits within canvas
- Adjust `position` to center properly

### Arrow Head Missing
- Increase `arrow_size` value
- Check `color` and `fill_color` settings
- Verify `stroke_width` is visible

## Related Documentation

- [SHAPES_GUIDE.md](SHAPES_GUIDE.md) - Complete shapes documentation
- [ARROW_TYPE_GUIDE.md](ARROW_TYPE_GUIDE.md) - Progressive arrow type
- [examples/curved_arrow_demo.json](examples/curved_arrow_demo.json) - Curved arrow examples
- [examples/circular_arrow_demo.json](examples/circular_arrow_demo.json) - Circular arrow examples

## Version History

- **v1.0** (2025-11) - Initial release of curved and circular arrow support
