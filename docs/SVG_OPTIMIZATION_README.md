# SVG Performance Optimization Examples

This directory contains examples demonstrating the SVG performance optimization features.

## Examples

### 1. `svg_cache_demo.py` - Cache Performance Demonstration

Demonstrates the performance benefits of SVG points caching.

**Run:**
```bash
python examples/svg_cache_demo.py
```

**What it shows:**
- First extraction time (without cache)
- Cached retrieval time
- Point scaling time
- Performance comparison and speedup
- Cache statistics

**Expected output:**
```
PERFORMANCE COMPARISON
   First run:   103.80ms
   Cached run:    0.53ms
   ────────────────────────
   Speedup:     196.38x faster
   Time saved:   99.5%
```

### 2. Using the Image-to-SVG Converter

**Basic conversion:**
```bash
# Convert a PNG to SVG
python image_to_svg_converter.py examples/logo.png examples/logo.svg
```

**With optimization:**
```bash
# Adjust simplification for smaller file
python image_to_svg_converter.py drawing.png drawing.svg --simplify 0.005

# Extract colors from original image
python image_to_svg_converter.py colored.png colored.svg --extract-colors

# For white backgrounds
python image_to_svg_converter.py whitebg.png output.svg --invert
```

**Batch conversion:**
```bash
# Convert all PNG files in current directory
python image_to_svg_converter.py --batch *.png
```

### 3. Using Converted SVG in Animation

After converting an image to SVG, use it in your animation config:

**config.json:**
```json
{
  "slides": [
    {
      "index": 0,
      "duration": 10,
      "layers": [
        {
          "type": "shape",
          "svg_path": "examples/logo.svg",
          "svg_sampling_rate": 10,
          "mode": "path_follow",
          "skip_rate": 5,
          "shape_config": {
            "color": "#2C3E50",
            "stroke_width": 3
          },
          "width": 1280,
          "height": 720
        }
      ]
    }
  ]
}
```

**Generate animation:**
```bash
python whiteboard_animator.py --config config.json
```

### 4. Cache Management

**View cache statistics:**
```bash
python whiteboard_animator.py --svg-cache-stats
```

Output:
```
📊 SVG Points Cache Statistics:
   Total cached SVG files: 15
   Total points cached: 45,230
   Database size: 125.43 KB
   Cache hits: 42
   Cache misses: 8
   Hit rate: 84.0%
```

**List cached files:**
```bash
python whiteboard_animator.py --svg-cache-list
```

**Clear cache:**
```bash
python whiteboard_animator.py --svg-cache-clear
```

## Performance Tips

### 1. Convert Images to SVG

For best performance, convert your PNG/JPG images to SVG:

**Before (PNG):**
```json
{
  "image_path": "logo.png",
  "mode": "draw",
  "skip_rate": 10
}
```
- Time per render: ~8 seconds
- Memory usage: High
- File size: 150 KB

**After (SVG):**
```json
{
  "type": "shape",
  "svg_path": "logo.svg",
  "mode": "path_follow",
  "skip_rate": 5
}
```
- First render: ~6 seconds (extraction + caching)
- Subsequent renders: ~2 seconds (cached)
- Memory usage: Low
- File size: 45 KB
- **67% faster after first render!**

### 2. Reuse SVG Files

The more you reuse the same SVG, the bigger the performance benefit:

| Renders | Without Cache | With Cache | Time Saved |
|---------|---------------|------------|------------|
| 1       | 6.0s          | 6.0s       | 0%         |
| 2       | 12.0s         | 8.0s       | 33%        |
| 5       | 30.0s         | 14.0s      | 53%        |
| 10      | 60.0s         | 24.0s      | 60%        |

### 3. Multiple Sizes

When rendering at different sizes, caching provides huge benefits:

**Scenario:** Render same content at 3 different resolutions

**Without cache:**
- 1920x1080: 6s (extract)
- 1280x720: 6s (extract again)
- 640x360: 6s (extract again)
- **Total: 18s**

**With cache:**
- 1920x1080: 6s (extract + cache)
- 1280x720: 0.5s (cached + scale)
- 640x360: 0.5s (cached + scale)
- **Total: 7s (61% faster!)**

### 4. Simplification Settings

Balance detail vs. performance when converting images:

| Simplify | Points | File Size | Quality | Speed |
|----------|--------|-----------|---------|-------|
| 0.0005   | High   | Large     | Best    | Slow  |
| 0.001    | Medium | Medium    | Great   | Good  |
| 0.005    | Low    | Small     | Good    | Fast  |
| 0.01     | Very Low | Tiny    | Fair    | Very Fast |

**Recommendation:** Start with `0.001` and adjust based on needs.

## Complete Workflow Example

### Step 1: Convert Your Images

```bash
# Convert logo
python image_to_svg_converter.py assets/logo.png assets/logo.svg --simplify 0.001

# Convert illustration with colors
python image_to_svg_converter.py assets/hero.png assets/hero.svg --extract-colors

# Batch convert all assets
python image_to_svg_converter.py --batch assets/*.png
```

### Step 2: Create Animation Config

**animation.json:**
```json
{
  "slides": [
    {
      "index": 0,
      "duration": 15,
      "layers": [
        {
          "type": "shape",
          "svg_path": "assets/logo.svg",
          "svg_sampling_rate": 10,
          "mode": "path_follow",
          "skip_rate": 5,
          "shape_config": {
            "color": "#2C3E50",
            "stroke_width": 3
          },
          "width": 1920,
          "height": 1080
        },
        {
          "type": "shape",
          "svg_path": "assets/hero.svg",
          "svg_sampling_rate": 8,
          "mode": "path_follow",
          "skip_rate": 3,
          "z_index": 2
        }
      ]
    }
  ]
}
```

### Step 3: Generate Animations

```bash
# First render (extracts and caches points)
python whiteboard_animator.py --config animation.json

# Different resolution (uses cached points!)
python whiteboard_animator.py --config animation.json --aspect-ratio 9:16
```

### Step 4: Check Performance

```bash
# View cache statistics
python whiteboard_animator.py --svg-cache-stats
```

## Troubleshooting

### Issue: "No contours found" when converting image

**Solution:**
1. Try lowering threshold: `--threshold 80`
2. Use `--invert` flag for white backgrounds
3. Reduce `--min-area` to capture smaller details

### Issue: Converted SVG is too large

**Solution:**
1. Increase simplification: `--simplify 0.005`
2. Increase min-area: `--min-area 200`
3. Use higher threshold: `--threshold 150`

### Issue: Missing fine details in converted SVG

**Solution:**
1. Lower simplification: `--simplify 0.0005`
2. Lower threshold: `--threshold 50`
3. Use Canny method: `--edge-method canny`

### Issue: Cache not working

**Check:**
1. File is local (not URL or temp file)
2. File hasn't been modified
3. Using same sampling_rate and reverse parameters

## Further Reading

- [SVG_PERFORMANCE_GUIDE.md](../SVG_PERFORMANCE_GUIDE.md) - Complete documentation
- [SHAPE_FROM_SVG_GUIDE.md](../SHAPE_FROM_SVG_GUIDE.md) - Using SVG shapes
- [test_svg_cache.py](../test_svg_cache.py) - Cache system tests
- [test_image_to_svg.py](../test_image_to_svg.py) - Converter tests

## Support

For questions or issues:
- Run the demo: `python examples/svg_cache_demo.py`
- Check cache stats: `python whiteboard_animator.py --svg-cache-stats`
- Review test files for usage examples

---

**Happy optimizing! 🚀**
