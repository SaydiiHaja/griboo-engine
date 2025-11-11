# Coloriage Feature Usage Examples

This document demonstrates how to use the coloriage (coloring) feature in the whiteboard animator.

## Overview

The coloriage feature progressively colors an image with hand animation, following different patterns:

- **diagonal**: Zigzag pattern from top-left to bottom-right
- **horizontal**: Left to right, top to bottom (row by row)
- **vertical**: Top to bottom, left to right (column by column)

## Usage Methods

### 1. Command Line (Single Image)

Use the `--mode coloriage` and `--coloriage-pattern` flags:

```bash
# Diagonal coloriage (default)
python whiteboard_animator.py image.png --mode coloriage

# Horizontal coloriage
python whiteboard_animator.py image.png --mode coloriage --coloriage-pattern horizontal

# Vertical coloriage
python whiteboard_animator.py image.png --mode coloriage --coloriage-pattern vertical
```

### 2. JSON Configuration (Single Slide)

Create a JSON config file with `mode` and `coloriage_pattern`:

```json
{
  "slides": [
    {
      "index": 0,
      "mode": "coloriage",
      "coloriage_pattern": "horizontal",
      "skip_rate": 5,
      "duration": 3
    }
  ]
}
```

Then run:

```bash
python whiteboard_animator.py image.png --config config.json
```

### 3. JSON Configuration (Multiple Slides)

Use different patterns for different slides:

```json
{
  "slides": [
    {
      "index": 0,
      "mode": "coloriage",
      "coloriage_pattern": "diagonal",
      "skip_rate": 5,
      "duration": 2
    },
    {
      "index": 1,
      "mode": "coloriage",
      "coloriage_pattern": "horizontal",
      "skip_rate": 5,
      "duration": 2
    },
    {
      "index": 2,
      "mode": "coloriage",
      "coloriage_pattern": "vertical",
      "skip_rate": 5,
      "duration": 2
    }
  ]
}
```

Then run:

```bash
python whiteboard_animator.py image1.png image2.png image3.png --config config.json
```

### 4. Layered Animations

Use coloriage mode for specific layers:

```json
{
  "canvas_width": 1920,
  "canvas_height": 1080,
  "slides": [
    {
      "index": 0,
      "layers": [
        {
          "type": "text",
          "mode": "coloriage",
          "coloriage_pattern": "horizontal",
          "text_config": {
            "text": "Colored Text",
            "font": "Arial",
            "size": 80,
            "color": [255, 0, 0]
          }
        },
        {
          "type": "image",
          "mode": "coloriage",
          "coloriage_pattern": "vertical",
          "image_path": "logo.png"
        }
      ]
    }
  ]
}
```

Then run:

```bash
python whiteboard_animator.py --config config.json
```

## Mode Options

All animation modes available:

- `draw` (default): Standard whiteboard drawing
- `coloriage`: Progressive coloring with hand
- `eraser`: Eraser animation
- `flood_fill`: Region-based filling
- `path_follow`: Follow predefined paths
- `path_follow_then_color`: Outline then color

## Pattern Options (for coloriage mode)

- `diagonal` (default): Zigzag from corner to corner
- `horizontal`: Row by row, left to right
- `vertical`: Column by column, top to bottom

## Combining with Other Options

You can combine coloriage with other features:

```bash
python whiteboard_animator.py image.png \
  --mode coloriage \
  --coloriage-pattern horizontal \
  --skip-rate 3 \
  --frame-rate 30 \
  --duration 5 \
  --aspect-ratio 16:9 \
  --quality 18 \
  --watermark logo.png
```

## Tips

1. **Skip Rate**: Lower values (1-3) create smoother but longer animations. Higher values (8-15) create faster animations.

2. **Pattern Selection**:
   - Use **diagonal** for a dynamic, professional look
   - Use **horizontal** for natural reading flow (text)
   - Use **vertical** for columnar content or Asian text

3. **Duration**: Set to 0 for intermediate slides, positive values for final slides to hold the image.

## Troubleshooting

If coloriage doesn't work:

1. Ensure you're using the correct mode: `--mode coloriage`
2. Verify the pattern name: `diagonal`, `horizontal`, or `vertical`
3. Check that the image has actual content (not just white background)
4. Try adjusting the skip rate for better results

## Examples

See `test_coloriage_config.json` for a working example configuration.
