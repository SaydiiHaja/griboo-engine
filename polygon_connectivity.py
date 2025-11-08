#!/usr/bin/env python3
"""
Polygon Connectivity Analyzer

This module provides utilities to detect and report on the connectivity status
of SVG polygons - whether they are connected (closed shapes) or isolated
(multiple disconnected segments marked with pen_up).

Connected polygons: Segments form a continuous path (closed shape, filled)
Isolated polygons: Contains pen_up markers indicating disconnected segments
"""

def is_polygon_closed(points, tolerance=0.01):
    """
    Check if a polygon is closed (start and end points meet).
    
    A polygon is considered closed if:
    1. The distance between the first and last point is within tolerance
    2. The polygon forms a complete loop
    
    Args:
        points: List of points with 'x' and 'y' coordinates
        tolerance: Maximum distance between start and end points to consider closed (default: 0.01)
    
    Returns:
        bool: True if the polygon is closed, False otherwise
    """
    if not points or len(points) < 3:
        return False
    
    # Get first and last points
    if isinstance(points[0], dict):
        first_x, first_y = points[0]['x'], points[0]['y']
        last_x, last_y = points[-1]['x'], points[-1]['y']
    else:
        first_x, first_y = points[0][0], points[0][1]
        last_x, last_y = points[-1][0], points[-1][1]
    
    # Calculate distance between first and last points
    distance = ((last_x - first_x) ** 2 + (last_y - first_y) ** 2) ** 0.5
    
    return distance <= tolerance


def close_polygon(points, tolerance=0.01):
    """
    Close a polygon by adding a point at the start position if needed.
    
    If the polygon is already closed (start and end points meet within tolerance),
    returns the points unchanged. Otherwise, adds a closing point.
    
    Args:
        points: List of points with 'x' and 'y' coordinates
        tolerance: Maximum distance to consider the polygon already closed (default: 0.01)
    
    Returns:
        list: Points with closing point added if needed
    """
    if not points or len(points) < 3:
        return points
    
    # Check if already closed
    if is_polygon_closed(points, tolerance):
        return points
    
    # Add closing point - copy the first point to the end
    closed_points = points.copy()
    if isinstance(points[0], dict):
        # Dict format - preserve all metadata
        closing_point = {"x": points[0]['x'], "y": points[0]['y']}
        # Preserve path_id if present
        if 'path_id' in points[0]:
            closing_point['path_id'] = points[0]['path_id']
        closed_points.append(closing_point)
    else:
        # Array format
        closed_points.append([points[0][0], points[0][1]])
    
    return closed_points


def analyze_polygon_connectivity(points):
    """
    Analyze whether a polygon has connected or isolated segments.
    
    Args:
        points: List of points, either as dicts with 'x', 'y', and optional 'pen_up',
                or as 2D arrays [[x, y], ...]
    
    Returns:
        dict: {
            'is_connected': bool,  # True if no pen_up markers (single connected path)
            'is_closed': bool,     # True if start and end points meet (closed polygon)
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
    
    # Check if the polygon is closed (start and end points meet)
    closed = is_polygon_closed(points)
    
    if is_connected:
        poly_type = 'connected'
        if closed:
            description = 'Connected closed polygon: Single continuous path forming a closed shape (start and end points meet)'
        else:
            description = 'Connected open polygon: Single continuous path (open shape, start and end points do not meet)'
    else:
        poly_type = 'isolated'
        if segment_count == 2:
            description = f'Isolated polygon: 2 disconnected segments (pen lifts detected)'
        else:
            description = f'Isolated polygon: {segment_count} disconnected segments (pen lifts detected)'
    
    return {
        'is_connected': is_connected,
        'is_closed': closed,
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
        if analysis['is_closed']:
            print(f"  🔒 Closed polygon: Start and end points meet")
            print(f"  💡 Forms a complete loop - can be filled")
        else:
            print(f"  🔓 Open polygon: Start and end points do not meet")
            print(f"  💡 Forms an open path - consider closing for fill operations")
    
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
        'is_closed': analysis['is_closed'],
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
    
    # Test 4: Closed polygon (start and end meet)
    closed_points = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 50, "y": 50},
        {"x": 10, "y": 50},
        {"x": 10, "y": 10}  # Closing point
    ]
    print("\nTest 4: Closed Polygon")
    print_connectivity_report(closed_points, "Closed Square")
    
    # Test 5: Close an open polygon
    open_triangle = [
        {"x": 10, "y": 10},
        {"x": 50, "y": 10},
        {"x": 30, "y": 50}
    ]
    print("\nTest 5: Close Open Polygon")
    print("Before closing:")
    print_connectivity_report(open_triangle, "Open Triangle")
    
    closed_triangle = close_polygon(open_triangle)
    print("\nAfter closing:")
    print_connectivity_report(closed_triangle, "Closed Triangle")
    print(f"Added {len(closed_triangle) - len(open_triangle)} point(s) to close the polygon")
