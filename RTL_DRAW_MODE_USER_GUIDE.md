# Right-to-Left Text Drawing Mode - User Guide

## What's New?

You can now control the direction of text animation! The new `draw_mode` parameter lets you choose whether text is drawn from left-to-right (default) or right-to-left.

## Quick Start

Add `"draw_mode": "rtl"` to your text layer configuration:

```json
{
  "type": "text",
  "text_config": {
    "text": "Hello World",
    "draw_mode": "rtl"
  }
}
```

That's it! Your text will now animate from right to left.

## When to Use RTL Draw Mode

### 1. For RTL Languages (Arabic, Hebrew, etc.)
Make the animation match the natural writing direction:

```json
{
  "type": "text",
  "text_config": {
    "text": "مرحبا بالعالم",
    "direction": "rtl",      // Renders text correctly
    "draw_mode": "rtl",      // Animates right-to-left
    "align": "right"
  }
}
```

### 2. For Stylistic Effects
Create dramatic reveals by animating backwards:

```json
{
  "type": "text",
  "text_config": {
    "text": "SURPRISE!",
    "draw_mode": "rtl",
    "align": "center"
  }
}
```

### 3. For Creative Animations
Mix LTR and RTL on the same screen for visual interest.

## Parameter Reference

| Parameter | Values | Default | Description |
|-----------|--------|---------|-------------|
| `draw_mode` | `"ltr"` or `"rtl"` | `"ltr"` | Animation direction |

## Examples

### Example 1: Basic RTL Animation
```json
{
  "slides": [{
    "duration": 5,
    "layers": [{
      "type": "text",
      "text_config": {
        "text": "Right to Left",
        "draw_mode": "rtl",
        "size": 48,
        "color": "#0066CC"
      }
    }]
  }]
}
```

### Example 2: Arabic Text with RTL Animation
```json
{
  "slides": [{
    "duration": 5,
    "layers": [{
      "type": "text",
      "text_config": {
        "text": "مرحبا بالعالم",
        "direction": "rtl",
        "draw_mode": "rtl",
        "align": "right",
        "size": 48,
        "color": "#009966"
      }
    }]
  }]
}
```

### Example 3: Mixed Directions
```json
{
  "slides": [{
    "duration": 8,
    "layers": [
      {
        "type": "text",
        "text_config": {
          "text": "Left to Right",
          "draw_mode": "ltr",
          "position": {"x": 960, "y": 300}
        }
      },
      {
        "type": "text",
        "text_config": {
          "text": "Right to Left",
          "draw_mode": "rtl",
          "position": {"x": 960, "y": 500}
        }
      }
    ]
  }]
}
```

## Important Notes

### Difference from `direction` Parameter

- **`direction`**: Controls how text is **rendered** (for RTL languages like Arabic)
- **`draw_mode`**: Controls how text is **animated** (the drawing direction)

You can use both together:
```json
{
  "text_config": {
    "text": "مرحبا",
    "direction": "rtl",    // Renders correctly
    "draw_mode": "rtl"     // Animates right-to-left
  }
}
```

### Works with All Text Features

RTL draw mode works with:
- ✅ Multi-line text
- ✅ Text effects (shadow, outline)
- ✅ All font styles
- ✅ All alignment options
- ✅ Vertical text
- ✅ All animation types

## Try It Out

Check out the example file: `examples/rtl_draw_mode_demo.json`

Run it with:
```bash
python griboo-engine.py examples/rtl_draw_mode_demo.json
```

## Need Help?

- See full documentation: `docs/ADVANCED_TEXT_FEATURES.md`
- Check implementation details: `RTL_DRAW_MODE_SUMMARY.md`
- View test examples: `tests/test_rtl_draw_mode.py`

Happy animating! 🎬✨
