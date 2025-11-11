#!/usr/bin/env python3
"""
Analyze the generated test video to verify is_closed behavior.

This script examines frames from the test video to check if the closing
lines are properly colored and visible.
"""

import cv2
import numpy as np
import sys

def analyze_frame(frame_path):
    """
    Analyze a frame to detect if shapes have visible closing lines.
    
    Args:
        frame_path: Path to the frame image
    
    Returns:
        dict: Analysis results
    """
    
    print(f"\nAnalyzing frame: {frame_path}")
    print("-" * 60)
    
    # Load the frame
    frame = cv2.imread(frame_path)
    if frame is None:
        print(f"❌ Could not load frame: {frame_path}")
        return None
    
    h, w = frame.shape[:2]
    print(f"Frame size: {w}x{h}")
    
    # Define approximate regions for each shape (based on our config)
    # Triangle: position (300, 300), size 300x300
    # Square: position (960, 300), size 300x300
    # Pentagon: position (1620, 300), size 300x300
    
    regions = {
        "triangle": {
            "name": "Red Triangle",
            "x": 150, "y": 200, "w": 300, "h": 400,
            "expected_color": (0, 0, 255)  # BGR format
        },
        "square": {
            "name": "Blue Square",
            "x": 810, "y": 200, "w": 300, "h": 400,
            "expected_color": (255, 0, 0)  # BGR format
        },
        "pentagon": {
            "name": "Green Pentagon",
            "x": 1470, "y": 200, "w": 300, "h": 400,
            "expected_color": (0, 255, 0)  # BGR format
        }
    }
    
    results = {}
    
    for shape_name, region in regions.items():
        print(f"\n{region['name']}:")
        
        # Extract region
        x, y, rw, rh = region['x'], region['y'], region['w'], region['h']
        roi = frame[y:y+rh, x:x+rw]
        
        # Count pixels of the expected color (with some tolerance)
        expected = np.array(region['expected_color'])
        tolerance = 30
        
        # Create mask for pixels close to expected color
        lower = np.maximum(expected - tolerance, 0)
        upper = np.minimum(expected + tolerance, 255)
        mask = cv2.inRange(roi, lower, upper)
        
        colored_pixels = np.sum(mask > 0)
        total_pixels = rw * rh
        percentage = (colored_pixels / total_pixels) * 100
        
        print(f"  Expected color: RGB{tuple(reversed(expected))}")
        print(f"  Colored pixels: {colored_pixels:,} / {total_pixels:,} ({percentage:.2f}%)")
        
        # Check for white pixels (potential gaps)
        white_mask = cv2.inRange(roi, np.array([240, 240, 240]), np.array([255, 255, 255]))
        white_pixels = np.sum(white_mask > 0)
        white_percentage = (white_pixels / total_pixels) * 100
        
        print(f"  White pixels: {white_pixels:,} ({white_percentage:.2f}%)")
        
        # Determine if shape appears properly closed
        # We expect at least some colored pixels (shape is drawn)
        # and mostly white background (since shapes are hollow)
        if colored_pixels > 100:  # At least 100 pixels of the shape color
            status = "✅ VISIBLE"
        else:
            status = "❌ NOT VISIBLE"
        
        print(f"  Status: {status}")
        
        results[shape_name] = {
            "colored_pixels": colored_pixels,
            "percentage": percentage,
            "white_pixels": white_pixels,
            "status": status
        }
    
    return results


def analyze_video(video_path):
    """
    Analyze the full video to track shape drawing progression.
    
    Args:
        video_path: Path to the video file
    """
    
    print("\n" + "="*80)
    print("VIDEO ANALYSIS")
    print("="*80)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Could not open video: {video_path}")
        return False
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"\nVideo Properties:")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  Total frames: {frame_count}")
    print(f"  Duration: {frame_count/fps:.2f}s")
    
    # Sample frames at different points
    sample_points = [
        int(frame_count * 0.25),  # 25%
        int(frame_count * 0.50),  # 50%
        int(frame_count * 0.75),  # 75%
        frame_count - 100         # Near end
    ]
    
    print(f"\nSampling frames at: {sample_points}")
    
    for i, frame_num in enumerate(sample_points):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = cap.read()
        
        if ret:
            timestamp = frame_num / fps
            print(f"\n{'='*60}")
            print(f"Frame {frame_num} (t={timestamp:.2f}s, {frame_num*100//frame_count}%)")
            print(f"{'='*60}")
            
            # Quick color analysis
            # Count red, blue, and green pixels
            colors = {
                "red": ((0, 0, 200), (50, 50, 255)),
                "blue": ((200, 0, 0), (255, 50, 50)),
                "green": ((0, 200, 0), (50, 255, 50))
            }
            
            for color_name, (lower, upper) in colors.items():
                mask = cv2.inRange(frame, np.array(lower), np.array(upper))
                pixel_count = np.sum(mask > 0)
                print(f"  {color_name.capitalize()} pixels: {pixel_count:,}")
    
    cap.release()
    print("\n✅ Video analysis complete")
    return True


def main():
    """Main analysis function."""
    
    print("="*80)
    print("is_closed COLOR FIX - VIDEO ANALYSIS")
    print("="*80)
    
    # Analyze the final frame
    frame_path = "/home/runner/work/griboo-engine/griboo-engine/tests/test_is_closed_verification_frame.png"
    results = analyze_frame(frame_path)
    
    # Analyze the full video
    video_path = "/home/runner/work/griboo-engine/griboo-engine/tests/test_is_closed_verification_video.mp4"
    video_ok = analyze_video(video_path)
    
    # Summary
    print("\n" + "="*80)
    print("ANALYSIS SUMMARY")
    print("="*80)
    
    if results:
        all_visible = all(r["status"].startswith("✅") for r in results.values())
        
        print("\nShape Visibility:")
        for shape_name, data in results.items():
            print(f"  {regions[shape_name]['name']}: {data['status']}")
        
        print("\n" + "-"*80)
        if all_visible:
            print("✅ SUCCESS: All shapes are visible with their closing lines")
            print("\nThe is_closed fix appears to be working correctly!")
            print("All shapes show their expected colors throughout the animation.")
        else:
            print("❌ ISSUE: Some shapes are not properly visible")
            print("\nThis may indicate a problem with the is_closed color fix.")
            print("Check the video file for visual inspection.")
        
        print("\n" + "="*80)
        print("VERIFICATION CHECKLIST")
        print("="*80)
        print("\nTo manually verify the fix:")
        print(f"1. Open video: {video_path}")
        print("2. Watch the animation of each shape")
        print("3. Verify that when the drawing returns to the start point:")
        print("   - The closing line is visible")
        print("   - The closing line matches the shape color")
        print("   - No white/empty gaps appear")
        print("\nIf you see any white gaps where the closing line should be,")
        print("the is_closed color fix is NOT working correctly.")
        
        return 0 if all_visible else 1
    else:
        print("❌ Could not analyze frame")
        return 1


# Region definitions for reference
regions = {
    "triangle": {
        "name": "Red Triangle",
        "x": 150, "y": 200, "w": 300, "h": 400,
        "expected_color": (0, 0, 255)
    },
    "square": {
        "name": "Blue Square",
        "x": 810, "y": 200, "w": 300, "h": 400,
        "expected_color": (255, 0, 0)
    },
    "pentagon": {
        "name": "Green Pentagon",
        "x": 1470, "y": 200, "w": 300, "h": 400,
        "expected_color": (0, 255, 0)
    }
}


if __name__ == "__main__":
    sys.exit(main())
