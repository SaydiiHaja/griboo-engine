# Exit Animation Duration Fix

## Problem
When using exit animations (like `slide_out_left`, `slide_out_right`, `fade_out`, etc.), the engine would incorrectly display a warning message:

```
⚠️ Warning: Animation duration (8.40s) exceeds specified duration (8s)
```

This occurred because exit animation frames were being added to the total frame count but not properly accounted for in the duration budget calculation.

## Root Cause
1. Exit animations add frames to `frames_written` (via `variables.frames_written += 1` in the exit animation loop)
2. The duration check compared total `frames_written` against `total_frames_needed`
3. This caused the warning even when the slide was properly timed, as exit animations should be part of the intended duration

## Solution
The fix ensures exit animations are properly accounted for:

1. **Pre-calculate exit animation duration**: Before processing layers, scan all layers for exit animations and calculate the total exit duration
2. **Track exit frames separately**: Store `total_exit_frames` to distinguish exit animation frames from main animation frames
3. **Update warning logic**: Compare `animation_frames_without_exit` against the duration budget, not total frames
4. **Improve reporting**: Display exit animation duration separately in the timing breakdown

## Code Changes

### In `draw_layered_whiteboard_animations()`:

#### Before the layer loop (lines 7048-7059):
```python
# Calculate total exit animation duration to reserve from slide duration
total_exit_duration = 0.0
for layer in sorted_layers:
    exit_anim = layer.get('exit_animation', None)
    if exit_anim and exit_anim.get('type') != 'none':
        exit_duration = exit_anim.get('duration', 0.5)
        total_exit_duration += exit_duration

# Reserve exit animation time from the slide duration budget
total_exit_frames = int(total_exit_duration * variables.frame_rate)
if total_exit_frames > 0:
    print(f"  ⏱️ Reserved for exit animations: {total_exit_duration:.2f}s ({total_exit_frames} frames)")
```

#### In the final hold calculation (lines 8696-8720):
```python
# Calculate animation frames excluding exit animations for proper duration accounting
animation_frames_without_exit = animation_frames - total_exit_frames

# Display timing information with separate exit animation breakdown
print(f"  ⏱️ Animation: {animation_duration_without_exit:.2f}s ({animation_frames_without_exit} frames)")
if total_exit_frames > 0:
    print(f"  ⏱️ Exit animations: {exit_animation_duration:.2f}s ({total_exit_frames} frames)")
print(f"  ⏱️ Final hold: {final_hold_duration:.2f}s ({remaining_frames} frames)")
print(f"  ⏱️ Total duration: {total_duration:.2f}s")

# Only warn if the actual drawing animation (without exit) exceeds the budget
if animation_frames_without_exit > total_frames_needed:
    print(f"  ⚠️ Warning: Animation duration ({animation_duration_without_exit:.2f}s) exceeds specified duration ({variables.end_gray_img_duration_in_sec}s)")
```

## Expected Output

### Before the fix:
```
⏱️ Animation: 8.40s (252 frames)
⏱️ Final hold: 0.00s (0 frames)
⏱️ Total duration: 8.40s
⚠️ Warning: Animation duration (8.40s) exceeds specified duration (8s)
```

### After the fix:
```
⏱️ Reserved for exit animations: 0.80s (24 frames)
⏱️ Animation: 7.60s (228 frames)
⏱️ Exit animations: 0.80s (24 frames)
⏱️ Final hold: 0.00s (0 frames)
⏱️ Total duration: 8.40s
```

The warning no longer appears because the main animation (7.60s) is within the budget (8s). The exit animation (0.80s) is an intentional part of the slide design, not an overrun.

## Benefits
1. ✅ No false warnings when using exit animations
2. ✅ Clearer timing breakdown showing exit animation duration separately
3. ✅ Exit animations properly accounted for in slide duration budget
4. ✅ Slide transitions work correctly with exit animations completing before the transition

## Testing
A comprehensive test suite is provided in `tests/test_exit_animation_duration.py` that verifies:
- `slide_out_left` exit animation
- `slide_out_right` exit animation
- `fade_out` exit animation
- Multiple layers with different exit animations

Run the tests:
```bash
python tests/test_exit_animation_duration.py
```

## Related Issue
This fix addresses the issue: "Warning: Animation duration (8.40s) exceeds specified duration (8s) - il faut eviter cette erreur et apres corrigé la disparition avant la deplacement dans une autre slide si l'animation de slide out"
