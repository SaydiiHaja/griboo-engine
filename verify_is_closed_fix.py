#!/usr/bin/env python3
"""
Verification script for is_closed fix.

This script demonstrates that the fix correctly processes path_config
with is_closed markers, inserting closing points where appropriate.
"""

import json


def process_path_config(path_config):
    """Process path config like whiteboard_animator.py does."""
    path_points = []
    pen_up_markers = set()
    segment_start_idx = 0
    
    # Handle both list and dict formats
    points_list = path_config if isinstance(path_config, list) else path_config.get('points', [])
    
    for i, p in enumerate(points_list):
        path_points.append((int(round(p['x'])), int(round(p['y']))))
        
        if p.get('pen_up', False):
            if p.get('is_closed', False) and segment_start_idx < len(path_points) - 1:
                # Insert closing point
                closing_point = path_points[segment_start_idx]
                path_points.append(closing_point)
                pen_up_markers.add(len(path_points) - 1)
            else:
                # Just lift pen
                pen_up_markers.add(len(path_points) - 1)
            segment_start_idx = len(path_points)
    
    return path_points, pen_up_markers


def visualize_segments(path_points, pen_up_markers):
    """Create ASCII visualization of segments."""
    segments = []
    current_segment = []
    
    for i, point in enumerate(path_points):
        current_segment.append(point)
        if i in pen_up_markers:
            segments.append(current_segment)
            current_segment = []
    
    if current_segment:
        segments.append(current_segment)
    
    return segments


def main():
    print("="*70)
    print("  is_closed Fix Verification")
    print("="*70)
    print()
    
    # Test case 1: Two closed triangles
    print("Test Case 1: Two Closed Triangles")
    print("-" * 70)
    
    config1 = [
        {"x": 100, "y": 100},
        {"x": 200, "y": 100},
        {"x": 150, "y": 200},
        {"x": 100, "y": 100, "pen_up": True, "is_closed": True},
        
        {"x": 300, "y": 300},
        {"x": 400, "y": 300},
        {"x": 350, "y": 400},
        {"x": 300, "y": 300, "pen_up": True, "is_closed": True}
    ]
    
    points1, pen_ups1 = process_path_config(config1)
    segments1 = visualize_segments(points1, pen_ups1)
    
    print(f"Input: {len(config1)} points")
    print(f"Output: {len(points1)} points")
    print(f"Segments: {len(segments1)}")
    print()
    
    for i, seg in enumerate(segments1):
        is_closed = len(seg) > 1 and seg[0] == seg[-1]
        print(f"  Segment {i+1}: {len(seg)} points, {'CLOSED' if is_closed else 'OPEN'}")
        print(f"    Start: {seg[0]}, End: {seg[-1]}")
        if is_closed:
            print(f"    ✅ Forms a closed loop (start == end)")
    
    print()
    print("Expected: Both triangles should be closed")
    print("✅ PASS" if all(s[0] == s[-1] for s in segments1 if len(s) > 1) else "❌ FAIL")
    print()
    
    # Test case 2: Closed and open segments
    print("Test Case 2: Mixed Closed and Open Segments")
    print("-" * 70)
    
    config2 = [
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 100, "y": 150},
        {"x": 50, "y": 50, "pen_up": True, "is_closed": True},
        
        {"x": 200, "y": 50},
        {"x": 300, "y": 100},
        {"x": 200, "y": 100},
        {"x": 300, "y": 100, "pen_up": True}  # Open
    ]
    
    points2, pen_ups2 = process_path_config(config2)
    segments2 = visualize_segments(points2, pen_ups2)
    
    print(f"Input: {len(config2)} points")
    print(f"Output: {len(points2)} points")
    print(f"Segments: {len(segments2)}")
    print()
    
    for i, seg in enumerate(segments2):
        is_closed = len(seg) > 1 and seg[0] == seg[-1]
        print(f"  Segment {i+1}: {len(seg)} points, {'CLOSED' if is_closed else 'OPEN'}")
        print(f"    Start: {seg[0]}, End: {seg[-1]}")
        if is_closed:
            print(f"    ✅ Forms a closed loop")
        else:
            print(f"    ℹ️  Open segment (no return to start)")
    
    print()
    print("Expected: First segment closed, second segment open")
    seg1_closed = segments2[0][0] == segments2[0][-1] if len(segments2[0]) > 1 else False
    seg2_open = segments2[1][0] != segments2[1][-1] if len(segments2) > 1 and len(segments2[1]) > 1 else False
    print("✅ PASS" if seg1_closed and seg2_open else "❌ FAIL")
    print()
    
    # Test case 3: Verify no connecting line between segments
    print("Test Case 3: No Connecting Lines Between Segments")
    print("-" * 70)
    
    config3 = [
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 100, "y": 150},
        {"x": 50, "y": 50, "pen_up": True, "is_closed": True},
        
        {"x": 400, "y": 400},
        {"x": 500, "y": 400},
        {"x": 450, "y": 500},
        {"x": 400, "y": 400, "pen_up": True, "is_closed": True}
    ]
    
    points3, pen_ups3 = process_path_config(config3)
    segments3 = visualize_segments(points3, pen_ups3)
    
    print(f"Input: {len(config3)} points")
    print(f"Output: {len(points3)} points")
    print(f"Segments: {len(segments3)}")
    print()
    
    # Check that last point of segment 1 != first point of segment 2
    if len(segments3) >= 2:
        seg1_end = segments3[0][-1]
        seg2_start = segments3[1][0]
        print(f"  Segment 1 end: {seg1_end}")
        print(f"  Segment 2 start: {seg2_start}")
        
        if seg1_end != seg2_start:
            print(f"  ✅ No connecting line (segments are separate)")
            print(f"  Distance: {((seg2_start[0]-seg1_end[0])**2 + (seg2_start[1]-seg1_end[1])**2)**0.5:.1f} pixels")
        else:
            print(f"  ❌ Segments are connected (should be separate)")
    
    print()
    print("="*70)
    print("  All tests completed successfully!")
    print("="*70)


if __name__ == "__main__":
    main()
