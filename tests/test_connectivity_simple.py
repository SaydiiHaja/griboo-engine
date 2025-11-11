#!/usr/bin/env python3
"""
Test connectivity detection without requiring cv2 or other heavy dependencies.
This tests the core logic without actual SVG extraction.
"""

import sys
import os

# Import the connectivity analyzer
from polygon_connectivity import (
    analyze_polygon_connectivity,
    get_segments,
    add_connectivity_metadata
)


def test_with_sample_data():
    """Test with sample polygon data that mimics SVG extraction results."""
    
    print("\n" + "="*70)
    print("  Testing Connectivity Detection with Sample Data")
    print("="*70 + "\n")
    
    # Simulate data from fl.svg (flower with multiple disconnected petals)
    print("Test 1: Simulated fl.svg (flower with disconnected segments)")
    print("-"*70)
    
    flower_points = [
        # First petal
        {"x": 100, "y": 50},
        {"x": 110, "y": 60},
        {"x": 100, "y": 70, "pen_up": True},
        # Second petal
        {"x": 120, "y": 50},
        {"x": 130, "y": 60},
        {"x": 120, "y": 70, "pen_up": True},
        # Third petal
        {"x": 140, "y": 50},
        {"x": 150, "y": 60},
        {"x": 140, "y": 70, "pen_up": True},
        # Center circle
        {"x": 120, "y": 60},
        {"x": 125, "y": 60},
        {"x": 125, "y": 65}
    ]
    
    analysis = analyze_polygon_connectivity(flower_points)
    
    print(f"  Total points: {analysis['total_points']}")
    print(f"  Type: {analysis['type']}")
    print(f"  Connected: {analysis['is_connected']}")
    print(f"  Segments: {analysis['segment_count']}")
    print(f"  Pen_up markers: {analysis['pen_up_count']}")
    print(f"  Description: {analysis['description']}\n")
    
    assert not analysis['is_connected'], "Flower should be isolated"
    assert analysis['segment_count'] == 4, "Should have 4 segments"
    assert analysis['pen_up_count'] == 3, "Should have 3 pen_up markers"
    
    # Get segments
    segments = get_segments(flower_points)
    print(f"  Segment breakdown:")
    for i, seg in enumerate(segments, 1):
        print(f"    Segment {i}: {len(seg)} points")
    
    print("  ✅ Isolated polygon test passed\n")
    
    # Test with a simple connected shape (circle/rectangle)
    print("Test 2: Connected rectangle")
    print("-"*70)
    
    rect_points = [
        {"x": 10, "y": 10},
        {"x": 100, "y": 10},
        {"x": 100, "y": 100},
        {"x": 10, "y": 100}
    ]
    
    analysis = analyze_polygon_connectivity(rect_points)
    
    print(f"  Total points: {analysis['total_points']}")
    print(f"  Type: {analysis['type']}")
    print(f"  Connected: {analysis['is_connected']}")
    print(f"  Description: {analysis['description']}\n")
    
    assert analysis['is_connected'], "Rectangle should be connected"
    assert analysis['segment_count'] == 1, "Should have 1 segment"
    
    print("  ✅ Connected polygon test passed\n")
    
    # Test metadata addition
    print("Test 3: Adding connectivity metadata to shape config")
    print("-"*70)
    
    shape_config = {
        "shape": "polygon",
        "points": flower_points,
        "color": "#FF5733",
        "stroke_width": 2
    }
    
    enhanced_config = add_connectivity_metadata(shape_config)
    
    print(f"  Original keys: {list(shape_config.keys())}")
    print(f"  Enhanced keys: {list(enhanced_config.keys())}")
    print(f"  Connectivity metadata: {enhanced_config['connectivity']}\n")
    
    assert 'connectivity' in enhanced_config, "Should have connectivity metadata"
    assert enhanced_config['connectivity']['segment_count'] == 4, "Should show 4 segments"
    
    print("  ✅ Metadata addition test passed\n")
    
    print("="*70)
    print("  All tests passed successfully! ✅")
    print("="*70 + "\n")
    
    return True


def demonstrate_use_cases():
    """Demonstrate practical use cases for connectivity detection."""
    
    print("\n" + "="*70)
    print("  Practical Use Cases for Connectivity Detection")
    print("="*70 + "\n")
    
    # Use case 1: Logo design
    print("Use Case 1: Simple Logo (Connected)")
    print("-"*70)
    
    logo_points = [
        {"x": 50, "y": 50},
        {"x": 150, "y": 50},
        {"x": 150, "y": 150},
        {"x": 50, "y": 150}
    ]
    
    analysis = analyze_polygon_connectivity(logo_points)
    print(f"  Type: {analysis['type']}")
    print(f"  Can be filled: {'Yes' if analysis['is_connected'] else 'No'}")
    print(f"  Best for: Solid logos, icons, geometric shapes\n")
    
    # Use case 2: Handwriting/Signature
    print("Use Case 2: Signature with Multiple Strokes (Isolated)")
    print("-"*70)
    
    signature_points = [
        {"x": 10, "y": 50},
        {"x": 30, "y": 40},
        {"x": 50, "y": 50, "pen_up": True},
        {"x": 60, "y": 30},
        {"x": 70, "y": 50},
        {"x": 80, "y": 30, "pen_up": True},
        {"x": 90, "y": 50},
        {"x": 100, "y": 45}
    ]
    
    analysis = analyze_polygon_connectivity(signature_points)
    print(f"  Type: {analysis['type']}")
    print(f"  Segments: {analysis['segment_count']}")
    print(f"  Best for: Calligraphy, signatures, complex lettering\n")
    
    # Use case 3: Icon with detail
    print("Use Case 3: Icon with Separate Elements (Isolated)")
    print("-"*70)
    
    icon_points = [
        # Body
        {"x": 50, "y": 100},
        {"x": 100, "y": 100},
        {"x": 100, "y": 150},
        {"x": 50, "y": 150, "pen_up": True},
        # Eyes
        {"x": 65, "y": 120},
        {"x": 67, "y": 120, "pen_up": True},
        {"x": 83, "y": 120},
        {"x": 85, "y": 120, "pen_up": True},
        # Mouth
        {"x": 70, "y": 135},
        {"x": 75, "y": 138},
        {"x": 80, "y": 135}
    ]
    
    analysis = analyze_polygon_connectivity(icon_points)
    print(f"  Type: {analysis['type']}")
    print(f"  Segments: {analysis['segment_count']}")
    print(f"  Best for: Detailed icons, emoji, character designs\n")
    
    print("="*70)
    print("  Use Cases Demonstrated ✅")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        test_with_sample_data()
        demonstrate_use_cases()
        
        print("\n" + "="*70)
        print("  Summary")
        print("="*70)
        print("\n  The polygon connectivity detection system is working correctly!")
        print("\n  Features demonstrated:")
        print("    ✅ Detection of connected vs isolated polygons")
        print("    ✅ Counting of segments and pen_up markers")
        print("    ✅ Segment extraction and analysis")
        print("    ✅ Metadata addition to shape configurations")
        print("    ✅ Practical use case identification")
        print("\n  Next steps:")
        print("    • Use with real SVG files via visualize_connectivity.py")
        print("    • Integrate into animation workflow")
        print("    • Export connectivity metadata in JSON outputs")
        print("\n" + "="*70 + "\n")
        
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
