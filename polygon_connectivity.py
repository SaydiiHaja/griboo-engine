#!/usr/bin/env python3
"""
Polygon Connectivity Analyzer

This module provides utilities to detect and report on the connectivity status
of SVG polygons - whether they are connected (closed shapes) or isolated
(multiple disconnected segments marked with pen_up).

Connected polygons: Segments form a continuous path (closed shape, filled)
Isolated polygons: Contains pen_up markers indicating disconnected segments
"""

def analyze_polygon_connectivity(points):
    """
    Analyze whether a polygon has connected or isolated segments.
    
    Args:
        points: List of points, either as dicts with 'x', 'y', and optional 'pen_up',
                or as 2D arrays [[x, y], ...]
    
    Returns:
        dict: {
            'is_connected': bool,  # True if no pen_up markers (single connected path)
            'segment_count': int,  # Number of disconnected segments
            'pen_up_count': int,   # Number of pen_up markers
            'pen_up_indices': list, # Indices where pen_up markers occur
            'total_points': int,
            'type': str,           # 'connected' or 'isolated'
            'description': str     # Human-readable description
        }
    """
    if not points:
        return {
            'is_connected': False,
            'segment_count': 0,
            'pen_up_count': 0,
            'pen_up_indices': [],
            'total_points': 0,
            'type': 'empty',
            'description': 'Empty polygon (no points)'
        }
    
    # Check if points are in dict format with pen_up support
    if isinstance(points[0], dict):
        pen_up_indices = [i for i, p in enumerate(points) if p.get('pen_up', False)]
        pen_up_count = len(pen_up_indices)
    else:
        # 2D array format doesn't support pen_up markers
        pen_up_indices = []
        pen_up_count = 0
    
    is_connected = pen_up_count == 0
    segment_count = pen_up_count + 1  # Each pen_up creates a new segment
    
    if is_connected:
        poly_type = 'connected'
        description = 'Connected polygon: Single continuous path (closed shape, can be filled)'
    else:
        poly_type = 'isolated'
        if segment_count == 2:
            description = f'Isolated polygon: 2 disconnected segments (pen lifts detected)'
        else:
            description = f'Isolated polygon: {segment_count} disconnected segments (pen lifts detected)'
    
    return {
        'is_connected': is_connected,
        'segment_count': segment_count,
        'pen_up_count': pen_up_count,
        'pen_up_indices': pen_up_indices,
        'total_points': len(points),
        'type': poly_type,
        'description': description
    }


def get_segments(points):
    """
    Split polygon points into separate segments at pen_up markers.
    
    Args:
        points: List of points with optional pen_up markers
    
    Returns:
        list: List of segments, where each segment is a list of points
    """
    if not points:
        return []
    
    # Handle 2D array format (no pen_up support)
    if not isinstance(points[0], dict):
        return [points]
    
    segments = []
    current_segment = []
    
    for p in points:
        current_segment.append(p)
        if p.get('pen_up', False):
            if current_segment:
                segments.append(current_segment)
            current_segment = []
    
    # Add remaining segment
    if current_segment:
        segments.append(current_segment)
    
    return segments


def print_connectivity_report(points, shape_name='Polygon'):
    """
    Print a detailed connectivity report for a polygon.
    
    Args:
        points: List of points to analyze
        shape_name: Name of the shape for the report
    """
    analysis = analyze_polygon_connectivity(points)
    
    print(f"\n{'='*60}")
    print(f"  🔍 Connectivity Analysis: {shape_name}")
    print(f"{'='*60}")
    print(f"  Total points: {analysis['total_points']}")
    print(f"  Type: {analysis['type'].upper()}")
    print(f"  Status: {analysis['description']}")
    
    if not analysis['is_connected']:
        print(f"\n  📊 Segment Details:")
        print(f"     - Number of segments: {analysis['segment_count']}")
        print(f"     - Pen lifts (pen_up markers): {analysis['pen_up_count']}")
        
        if analysis['pen_up_indices']:
            indices_str = ', '.join(str(i) for i in analysis['pen_up_indices'][:10])
            if len(analysis['pen_up_indices']) > 10:
                indices_str += f", ... ({len(analysis['pen_up_indices'])} total)"
            print(f"     - Pen lift positions: {indices_str}")
        
        segments = get_segments(points)
        print(f"\n  📏 Segment Breakdown:")
        for i, seg in enumerate(segments, 1):
            print(f"     Segment {i}: {len(seg)} points")
    else:
        print(f"  ✅ This is a connected polygon (single continuous path)")
        print(f"  💡 Can be filled or rendered as a closed shape")
    
    print(f"{'='*60}\n")
    
    return analysis


def add_connectivity_metadata(shape_config):
    """
    Add connectivity metadata to a shape configuration.
    
    Args:
        shape_config: Shape configuration dict with 'points' key
    
    Returns:
        dict: Updated shape_config with connectivity metadata
    """
    if 'points' not in shape_config:
        return shape_config
    
    points = shape_config['points']
    analysis = analyze_polygon_connectivity(points)
    
    # Add connectivity metadata
    shape_config['connectivity'] = {
        'is_connected': analysis['is_connected'],
        'type': analysis['type'],
        'segment_count': analysis['segment_count'],
        'pen_up_count': analysis['pen_up_count']
    }
    
    return shape_config


if __name__ == "__main__":
    # Example usage and tests
    print("Testing Polygon Connectivity Analyzer\n")
    
    # Test 1: Connected polygon (no pen_up markers)
    connected_points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50}
    ]
    print("Test 1: Connected Polygon")
    print_connectivity_report(connected_points, "Square")
    
    # Test 2: Isolated polygon (with pen_up markers)
    isolated_points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10, "pen_up": True},
        {"x": 10, "y": 50},
        {"x": 50, "y": 50, "pen_up": True},
        {"x": 30, "y": 30},
        {"x": 40, "y": 40}
    ]
    print("\nTest 2: Isolated Polygon")
    print_connectivity_report(isolated_points, "Multi-segment Shape")
    
    # Test 3: 2D array format
    array_points = [[10, 10], [50, 10], [50, 50], [10, 50]]
    print("\nTest 3: 2D Array Format")
    print_connectivity_report(array_points, "Array Polygon")
