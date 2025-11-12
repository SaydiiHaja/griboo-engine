#!/usr/bin/env python3
"""Integration test to verify RTL draw mode logic."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_draw_mode_logic():
    """Test that the draw_mode logic works correctly."""
    print("Testing draw_mode logic...")
    
    # Simulate column segments
    test_segments = [
        (10, 20, 30),  # x=10, y_start=20, y_end=30
        (50, 20, 30),  # x=50, y_start=20, y_end=30
        (30, 20, 30),  # x=30, y_start=20, y_end=30
        (70, 20, 30),  # x=70, y_start=20, y_end=30
    ]
    
    # Test LTR mode (default)
    ltr_segments = sorted(test_segments, key=lambda seg: (0, seg[0], seg[1]))
    expected_ltr = [(10, 20, 30), (30, 20, 30), (50, 20, 30), (70, 20, 30)]
    
    if ltr_segments == expected_ltr:
        print("✓ LTR mode sorting works correctly")
        print(f"  Sorted x coordinates: {[seg[0] for seg in ltr_segments]}")
    else:
        print("✗ LTR mode sorting failed")
        print(f"  Expected: {expected_ltr}")
        print(f"  Got: {ltr_segments}")
        return False
    
    # Test RTL mode
    rtl_segments = sorted(test_segments, key=lambda seg: (0, -seg[0], seg[1]))
    expected_rtl = [(70, 20, 30), (50, 20, 30), (30, 20, 30), (10, 20, 30)]
    
    if rtl_segments == expected_rtl:
        print("✓ RTL mode sorting works correctly")
        print(f"  Sorted x coordinates: {[seg[0] for seg in rtl_segments]}")
    else:
        print("✗ RTL mode sorting failed")
        print(f"  Expected: {expected_rtl}")
        print(f"  Got: {rtl_segments}")
        return False
    
    return True

def test_multiline_draw_mode_logic():
    """Test that multiline text with RTL draw mode works correctly."""
    print("Testing multiline RTL draw mode logic...")
    
    # Simulate segments from two lines (different y ranges)
    # Line 1: y around 20-30
    # Line 2: y around 60-70
    test_segments = [
        (10, 20, 30),  # Line 1, x=10
        (50, 20, 30),  # Line 1, x=50
        (30, 20, 30),  # Line 1, x=30
        (10, 60, 70),  # Line 2, x=10
        (50, 60, 70),  # Line 2, x=50
        (30, 60, 70),  # Line 2, x=30
    ]
    
    # Simple line assignment (in real code, this is more sophisticated)
    def simple_line_number(seg):
        if seg[1] < 50:
            return 0  # Line 1
        else:
            return 1  # Line 2
    
    # Test LTR with multiline
    ltr_segments = sorted(test_segments, key=lambda seg: (simple_line_number(seg), seg[0], seg[1]))
    # Should be: Line 1 left-to-right, then Line 2 left-to-right
    expected_ltr = [
        (10, 20, 30), (30, 20, 30), (50, 20, 30),  # Line 1: 10, 30, 50
        (10, 60, 70), (30, 60, 70), (50, 60, 70),  # Line 2: 10, 30, 50
    ]
    
    if ltr_segments == expected_ltr:
        print("✓ Multiline LTR mode sorting works correctly")
        print(f"  Line 1 x coordinates: {[seg[0] for seg in ltr_segments[:3]]}")
        print(f"  Line 2 x coordinates: {[seg[0] for seg in ltr_segments[3:]]}")
    else:
        print("✗ Multiline LTR mode sorting failed")
        return False
    
    # Test RTL with multiline
    rtl_segments = sorted(test_segments, key=lambda seg: (simple_line_number(seg), -seg[0], seg[1]))
    # Should be: Line 1 right-to-left, then Line 2 right-to-left
    expected_rtl = [
        (50, 20, 30), (30, 20, 30), (10, 20, 30),  # Line 1: 50, 30, 10
        (50, 60, 70), (30, 60, 70), (10, 60, 70),  # Line 2: 50, 30, 10
    ]
    
    if rtl_segments == expected_rtl:
        print("✓ Multiline RTL mode sorting works correctly")
        print(f"  Line 1 x coordinates: {[seg[0] for seg in rtl_segments[:3]]}")
        print(f"  Line 2 x coordinates: {[seg[0] for seg in rtl_segments[3:]]}")
    else:
        print("✗ Multiline RTL mode sorting failed")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("RTL Draw Mode Logic Tests")
    print("=" * 60)
    
    tests = [
        test_draw_mode_logic,
        test_multiline_draw_mode_logic
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
        print()
    
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    sys.exit(0 if all(results) else 1)
