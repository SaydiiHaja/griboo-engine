# SVG Color Inheritance Fix

## Problem

SVG files that define `fill` or `stroke` attributes on parent elements (like `<svg>` or `<g>`) instead of directly on `<path>` elements were not having their colors extracted correctly. This caused filled shapes to render as outlines only.

### Example: fl.svg

The fl.svg file has this structure:

```xml
<svg fill="#000000" ...>
  <g>
    <path d="..." />
  </g>
</svg>
```

The `fill="#000000"` is on the root `<svg>` element, not on the `<path>` element.

## Root Cause

The `extract_svg_colors()` function in `docs/path_extractor.py` only checked the `<path>` element's attributes:

```python
# OLD CODE - only checked path element
path_elem = paths[0]
fill = path_elem.get('fill')  # Would return None for fl.svg
```

It didn't check parent elements for inherited attributes, which is how SVG colors work (following CSS inheritance rules).

## Solution

Modified `extract_svg_colors()` to traverse up the SVG element tree and collect inherited colors from parent elements:

```python
# NEW CODE - checks parent elements too
parent_map = {c: p for p in tree.iter() for c in p}
while current in parent_map:
    parent = parent_map[current]
    parent_fill = parent.get('fill')
    if parent_fill and parent_fill != 'none':
        parent_colors['fill'] = parent_fill
    current = parent
```

The function now:
1. Builds a parent map for efficient traversal
2. Walks up from the path element to the root
3. Collects fill and stroke colors from parent elements
4. Gives priority to colors defined directly on the path element

## Results

### Before Fix
- fl.svg: `colors = None` ❌
- aa.svg: `colors = None` ❌
- ci.svg: `colors = None` ❌

### After Fix
- fl.svg: `colors = {'fill': '#000000', 'stroke': None}` ✅
- aa.svg: `colors = {'fill': '#000000', 'stroke': None}` ✅
- ci.svg: `colors = {'fill': '#000000', 'stroke': None}` ✅

## Visual Comparison

When rendering these SVG files:

**Before Fix (outline only):**
```
┌─────────────┐
│   ╱───╲     │  <- Only the outline is drawn
│  │     │    │
│   ╲───╱     │
└─────────────┘
```

**After Fix (with fill):**
```
┌─────────────┐
│   ╱███╲     │  <- Shape is filled in black
│  │█████│    │
│   ╲███╱     │
└─────────────┘
```

## Testing

Created comprehensive tests to verify the fix:

1. **test_svg_color_inheritance.py** - Tests color extraction from parent elements
2. **test_svg_extraction_comprehensive.py** - Full workflow test including points and colors
3. **test_fl_svg_pen_up.py** - Existing test, still passes ✅

All tests pass successfully.

## Impact

This fix ensures that SVG files render correctly with their intended fill colors, matching the original SVG appearance. It properly supports the standard SVG color inheritance mechanism where colors can be defined on parent elements.

## Files Changed

- `docs/path_extractor.py` - Modified `extract_svg_colors()` function
- `test_svg_color_inheritance.py` - New test for color inheritance
- `test_svg_extraction_comprehensive.py` - New comprehensive test

## Backward Compatibility

✅ The fix is fully backward compatible:
- SVG files with colors on path elements work as before
- SVG files without colors continue to return `None`
- No breaking changes to the API or return values
