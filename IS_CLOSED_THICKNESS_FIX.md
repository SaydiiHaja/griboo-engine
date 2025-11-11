# Fix for is_close Line Thickness Issue

## Problem
The closing lines drawn when `is_closed=True` were appearing too thick and too dark/black compared to regular lines in the drawing animation.

## Root Cause
In `griboo-engine.py`, the closing lines were using a different thickness calculation than regular lines:

- **Regular lines**: `thickness = PATH_FOLLOW_DRAW_RADIUS * 2` (equals 4)
- **Closing lines**: `close_thickness = PATH_FOLLOW_DRAW_RADIUS * 2 + PATH_FOLLOW_CAP_RADIUS_BUFFER` (equals 6)

This made the closing lines appear 50% thicker than regular lines, creating a visual inconsistency.

## Solution
Changed the closing line thickness to match regular lines by using `PATH_FOLLOW_DRAW_RADIUS * 2` instead of adding the `PATH_FOLLOW_CAP_RADIUS_BUFFER`.

### Changes Made
Updated two occurrences in `griboo-engine.py`:
1. Line ~5836 (first closing line drawing section)
2. Line ~6028 (second closing line drawing section)

Both now use:
```python
cv2.line(line_mask, closing_start, closing_end, 255, thickness=PATH_FOLLOW_DRAW_RADIUS * 2, lineType=cv2.LINE_AA)
```

Instead of:
```python
close_thickness = PATH_FOLLOW_DRAW_RADIUS * 2 + PATH_FOLLOW_CAP_RADIUS_BUFFER
cv2.line(line_mask, closing_start, closing_end, 255, thickness=close_thickness, lineType=cv2.LINE_AA)
```

## Testing
### Manual Testing
A test configuration is available at `tests/test_is_closed_thickness_fix.json` which demonstrates:
- A blue square with `is_closed=True`
- A red triangle with `is_closed=True`

Run the test with:
```bash
python3 griboo-engine.py tests/test_is_closed_thickness_fix.json
```

### Expected Results
- The closing lines should have the same visual weight as the other lines
- No thick or dark closing lines should be visible
- All lines should appear uniform in thickness and color

### Automated Testing
The existing test `tests/test_is_closed_color_fix.py` passes successfully with this change.

## Visual Impact
### Before
- Closing lines: 6 pixels thick
- Regular lines: 4 pixels thick
- Result: 50% thicker closing lines that stand out visually

### After
- Closing lines: 4 pixels thick
- Regular lines: 4 pixels thick
- Result: Uniform line thickness throughout the drawing

## Notes
The color handling for closing lines was already correct based on previous fixes that ensure:
1. Colors are sampled from `drawn_frame` (already drawn pixels)
2. Search radius is sufficient to find nearby drawn pixels
3. Fallback to black only when absolutely no other color is available

This fix specifically addresses only the thickness aesthetic issue reported in the GitHub issue.
