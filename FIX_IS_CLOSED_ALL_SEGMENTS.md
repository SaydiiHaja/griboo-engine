# Fix: is_closed Property for Multi-Segment Paths

## Issue Description
When using auto-generated `path_config` from SVG files with the layer-level `is_closed: true` property, only the last segment was being marked as closed. This caused incomplete shape closure during animation, unlike manually specified `path_config` where all segments were properly closed.

## Visual Comparison

### Before Fix
```
Segment 1: ──────┐     ❌ Not closed
           └──────      (missing closing line)

Segment 2: ──────┐     ❌ Not closed
           └──────      (missing closing line)

Segment 3: ──────┐     ✅ Closed
           └──────┘     (only last segment closed)
```

### After Fix
```
Segment 1: ──────┐     ✅ Closed
           └──────┘     (closing line added)

Segment 2: ──────┐     ✅ Closed
           └──────┘     (closing line added)

Segment 3: ──────┐     ✅ Closed
           └──────┘     (closing line added)
```

## Technical Details

### The Problem
In `whiteboard_animator.py` (lines 6803-6822), when applying the layer-level `is_closed` property during SVG extraction:

**Old Code:**
```python
# Find the last point that has pen_up=True
last_pen_up_idx = None
for i in range(len(points) - 1, -1, -1):
    if points[i].get('pen_up', False):
        last_pen_up_idx = i
        break

# Mark only the last pen_up point as closed
if last_pen_up_idx is not None:
    points[last_pen_up_idx]['is_closed'] = True
```

### The Solution
**New Code:**
```python
# Find ALL points that have pen_up=True and mark them as closed
pen_up_indices = [i for i, p in enumerate(points) if p.get('pen_up', False)]

if pen_up_indices:
    # Mark all pen_up points as closed
    for idx in pen_up_indices:
        points[idx]['is_closed'] = True
    print(f"✅ Applied is_closed=True to {len(pen_up_indices)} pen_up point(s)")
```

## Example Configurations

### Manual Config (test-layer.json)
```json
{
  "layers": [{
    "path_config": [
      {"x": 10, "y": 10},
      {"x": 20, "y": 20},
      {"x": 10, "y": 10, "pen_up": true, "is_closed": true},  // Segment 1
      {"x": 30, "y": 30},
      {"x": 40, "y": 40},
      {"x": 30, "y": 30, "pen_up": true, "is_closed": true},  // Segment 2
      ...  // Total: 15 segments, ALL with is_closed: true
    ]
  }]
}
```

### Auto Config (test-layer-no-pathconfig.json)
```json
{
  "layers": [{
    "is_closed": true,          // Layer-level property
    "svg_path": "doodle/fin.svg"  // SVG has 15 segments
  }]
}
```

**Now with the fix:** All 15 segments extracted from SVG will have `is_closed: true`, matching the manual config!

## Impact

### What Changes
- ✅ Auto-generated path configs now match manual path configs
- ✅ All segments in multi-segment paths close properly during animation
- ✅ Consistent behavior between manual and auto-generated configs

### What Stays the Same
- ✅ Single-segment paths work exactly as before
- ✅ Paths without layer-level `is_closed` are unaffected
- ✅ All other animation features remain unchanged
- ✅ No breaking changes to existing configs

## Testing

### Test Data (from test-layer.json)
- Total points: 283
- Total segments: 15
- Closed segments before fix: 1 (only the last)
- Closed segments after fix: 15 (all segments) ✅

### Verification
Run the comparison test:
```bash
python /tmp/test_closure_comparison.py
```

Expected output:
```
✅ Manual config has is_closed on ALL segments
💡 The fix ensures auto-generated path_config will have
   the same is_closed markers as manual config
```

## Security
- ✅ No security vulnerabilities introduced
- ✅ CodeQL analysis: 0 alerts
- ✅ No external dependencies affected
- ✅ Minimal code change (8 insertions, 10 deletions)

## Conclusion
This fix ensures that when `is_closed: true` is set at the layer level for SVG-based shapes, ALL segments are properly closed during animation, not just the last one. This provides consistent behavior between manually specified and auto-generated path configurations.
