#!/usr/bin/env python3
"""
Visual Polygon Connectivity Analyzer

This tool analyzes SVG files and creates a visual representation showing:
- Whether polygons are connected or isolated
- Where pen_up markers occur
- Segment boundaries
- Connectivity statistics
"""

import sys
import os
import json

# Add docs directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

try:
    from polygon_connectivity import (
        analyze_polygon_connectivity,
        get_segments,
        print_connectivity_report
    )
    from path_extractor import extract_path_points
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Make sure polygon_connectivity.py and docs/path_extractor.py are available")
    sys.exit(1)


def analyze_svg_file(svg_path, sampling_rate=10):
    """
    Analyze an SVG file and display detailed connectivity information.
    
    Args:
        svg_path: Path to SVG file
        sampling_rate: Sampling rate for point extraction
    """
    print("\n" + "="*70)
    print(f"  SVG Polygon Connectivity Analysis")
    print("="*70)
    print(f"\nFile: {svg_path}\n")
    
    if not os.path.exists(svg_path):
        print(f"❌ Error: File not found: {svg_path}")
        print(f"   Expected path (relative to current directory): {os.path.abspath(svg_path)}")
        print(f"   Make sure the SVG file exists at the specified location")
        return None
    
    try:
        # Extract points from SVG
        points = extract_path_points(svg_path, sampling_rate=sampling_rate)
        
        if not points:
            print("❌ No points extracted from SVG")
            return None
        
        # Analyze connectivity
        analysis = analyze_polygon_connectivity(points)
        
        # Display detailed report
        print("\n" + "-"*70)
        print("  📊 CONNECTIVITY ANALYSIS REPORT")
        print("-"*70)
        
        print(f"\n  Total Points: {analysis['total_points']}")
        print(f"  Polygon Type: {analysis['type'].upper()}")
        print(f"  Status: {analysis['description']}")
        
        if not analysis['is_connected']:
            print(f"\n  Disconnection Details:")
            print(f"    • Number of segments: {analysis['segment_count']}")
            print(f"    • Pen lift markers: {analysis['pen_up_count']}")
            
            # Get segments
            segments = get_segments(points)
            print(f"\n  Segment Breakdown:")
            for i, seg in enumerate(segments, 1):
                first = seg[0]
                last = seg[-1]
                print(f"    Segment {i}:")
                print(f"      - Points: {len(seg)}")
                print(f"      - Start: ({first['x']:.1f}, {first['y']:.1f})")
                print(f"      - End: ({last['x']:.1f}, {last['y']:.1f})")
            
            if analysis['pen_up_indices']:
                print(f"\n  Pen Lift Locations (point indices):")
                indices_str = ', '.join(str(i) for i in analysis['pen_up_indices'])
                print(f"    {indices_str}")
        else:
            print(f"\n  ✅ This is a connected polygon")
            print(f"  💡 Characteristics:")
            print(f"    • Single continuous path")
            print(f"    • Can be filled/closed")
            print(f"    • No disconnected segments")
        
        print("\n" + "-"*70)
        
        # Export analysis to JSON
        output_file = svg_path.replace('.svg', '_connectivity_analysis.json')
        export_data = {
            "source_file": svg_path,
            "connectivity": {
                "is_connected": analysis['is_connected'],
                "type": analysis['type'],
                "segment_count": analysis['segment_count'],
                "pen_up_count": analysis['pen_up_count'],
                "total_points": analysis['total_points'],
                "description": analysis['description']
            },
            "segments": []
        }
        
        if not analysis['is_connected']:
            segments = get_segments(points)
            for i, seg in enumerate(segments, 1):
                export_data["segments"].append({
                    "segment_id": i,
                    "point_count": len(seg),
                    "start": {"x": seg[0]['x'], "y": seg[0]['y']},
                    "end": {"x": seg[-1]['x'], "y": seg[-1]['y']}
                })
        
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"\n  💾 Analysis exported to: {output_file}")
        print("="*70 + "\n")
        
        return analysis
        
    except Exception as e:
        print(f"\n❌ Error analyzing SVG: {e}")
        import traceback
        traceback.print_exc()
        return None


def compare_svg_files(svg_paths):
    """
    Compare connectivity of multiple SVG files.
    
    Args:
        svg_paths: List of SVG file paths
    """
    print("\n" + "="*70)
    print(f"  Comparing {len(svg_paths)} SVG Files")
    print("="*70 + "\n")
    
    results = []
    for svg_path in svg_paths:
        print(f"Analyzing: {os.path.basename(svg_path)}")
        try:
            points = extract_path_points(svg_path, sampling_rate=10)
            analysis = analyze_polygon_connectivity(points)
            results.append({
                'file': os.path.basename(svg_path),
                'analysis': analysis
            })
        except Exception as e:
            print(f"  ❌ Error: {e}\n")
            continue
    
    # Display comparison table
    print("\n" + "-"*70)
    print("  📊 COMPARISON SUMMARY")
    print("-"*70)
    print(f"\n  {'File':<30} {'Type':<15} {'Segments':<10} {'Points':<10}")
    print("  " + "-"*65)
    
    for result in results:
        file_name = result['file']
        analysis = result['analysis']
        poly_type = analysis['type']
        segments = analysis['segment_count']
        points = analysis['total_points']
        
        print(f"  {file_name:<30} {poly_type:<15} {segments:<10} {points:<10}")
    
    print("="*70 + "\n")


def main():
    """Main entry point for the visual analyzer."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python visualize_connectivity.py <svg_file>")
        print("  python visualize_connectivity.py <svg_file1> <svg_file2> ... (compare multiple)")
        print("\nExamples:")
        print("  python visualize_connectivity.py doodle/fl.svg")
        print("  python visualize_connectivity.py doodle/*.svg")
        sys.exit(1)
    
    svg_paths = sys.argv[1:]
    
    if len(svg_paths) == 1:
        # Analyze single file
        analyze_svg_file(svg_paths[0])
    else:
        # Compare multiple files
        compare_svg_files(svg_paths)


if __name__ == "__main__":
    main()
