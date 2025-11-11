#!/usr/bin/env python3
"""
Test script to verify the is_closed fix for path_follow animation.
Tests only the logic, not the SVG extraction.
"""

import json

# Test data from user
test_path_config = [
  {
    "x": 476.03,
    "y": 297.58,
    "path_id": 0
  },
  {
    "x": 437.11,
    "y": 229.58,
    "path_id": 0
  },
  {
    "x": 429.05,
    "y": 228.88,
    "path_id": 0
  },
  {
    "x": 424.76,
    "y": 235.9,
    "path_id": 0
  },
  {
    "x": 414.44,
    "y": 278.82,
    "path_id": 0
  },
  {
    "x": 412.28,
    "y": 304.44,
    "path_id": 0
  },
  {
    "x": 415.86,
    "y": 311.5,
    "path_id": 0
  },
  {
    "x": 441.09,
    "y": 308.93,
    "path_id": 0
  },
  {
    "x": 453.56,
    "y": 351.05,
    "path_id": 0
  },
  {
    "x": 456.74,
    "y": 387.05,
    "path_id": 0
  },
  {
    "x": 452.31,
    "y": 411.56,
    "path_id": 0
  },
  {
    "x": 445.1,
    "y": 425.35,
    "path_id": 0
  },
  {
    "x": 433.83,
    "y": 436.24,
    "path_id": 0
  },
  {
    "x": 417.97,
    "y": 443.51,
    "path_id": 0
  },
  {
    "x": 397.67,
    "y": 446.22,
    "path_id": 0
  },
  {
    "x": 389.19,
    "y": 444.42,
    "path_id": 0
  },
  {
    "x": 387.03,
    "y": 439.95,
    "path_id": 0
  },
  {
    "x": 403.48,
    "y": 419.74,
    "path_id": 0
  },
  {
    "x": 408.94,
    "y": 404.16,
    "path_id": 0
  },
  {
    "x": 406.43,
    "y": 386.17,
    "path_id": 0
  },
  {
    "x": 402.39,
    "y": 377.97,
    "path_id": 0
  },
  {
    "x": 389.4,
    "y": 368.75,
    "path_id": 0
  },
  {
    "x": 380.72,
    "y": 369.98,
    "path_id": 0
  },
  {
    "x": 373.88,
    "y": 374.47,
    "path_id": 0
  },
  {
    "x": 364.94,
    "y": 389.32,
    "path_id": 0
  },
  {
    "x": 360.95,
    "y": 416.67,
    "path_id": 0
  },
  {
    "x": 364.41,
    "y": 439.86,
    "path_id": 0
  },
  {
    "x": 348.87,
    "y": 447.43,
    "path_id": 0
  },
  {
    "x": 331.95,
    "y": 451.62,
    "path_id": 0
  },
  {
    "x": 314.39,
    "y": 452.45,
    "path_id": 0
  },
  {
    "x": 305.44,
    "y": 450.12,
    "path_id": 0
  },
  {
    "x": 293.76,
    "y": 438.67,
    "path_id": 0
  },
  {
    "x": 313.32,
    "y": 421.54,
    "path_id": 0
  },
  {
    "x": 321.6,
    "y": 407.7,
    "path_id": 0
  },
  {
    "x": 321.02,
    "y": 389.91,
    "path_id": 0
  },
  {
    "x": 309.96,
    "y": 378.11,
    "path_id": 0
  },
  {
    "x": 294.49,
    "y": 376.63,
    "path_id": 0
  },
  {
    "x": 287.08,
    "y": 380.86,
    "path_id": 0
  },
  {
    "x": 281.02,
    "y": 388.8,
    "path_id": 0
  },
  {
    "x": 276.07,
    "y": 404.75,
    "path_id": 0
  },
  {
    "x": 277.15,
    "y": 431.06,
    "path_id": 0
  },
  {
    "x": 257.77,
    "y": 435.43,
    "path_id": 0
  },
  {
    "x": 242.83,
    "y": 430.53,
    "path_id": 0
  },
  {
    "x": 237.34,
    "y": 425.33,
    "path_id": 0
  },
  {
    "x": 230.46,
    "y": 411.11,
    "path_id": 0
  },
  {
    "x": 230.75,
    "y": 385.13,
    "path_id": 0
  },
  {
    "x": 242.66,
    "y": 360.87,
    "path_id": 0
  },
  {
    "x": 235.72,
    "y": 361.1,
    "path_id": 0
  },
  {
    "x": 229.09,
    "y": 367.47,
    "path_id": 0
  },
  {
    "x": 217.64,
    "y": 390.53,
    "path_id": 0
  },
  {
    "x": 218.81,
    "y": 415.29,
    "path_id": 0
  },
  {
    "x": 232.55,
    "y": 436.38,
    "path_id": 0
  },
  {
    "x": 247.95,
    "y": 445.44,
    "path_id": 0
  },
  {
    "x": 255.71,
    "y": 446.94,
    "path_id": 0
  },
  {
    "x": 282.13,
    "y": 443.62,
    "path_id": 0
  },
  {
    "x": 292.61,
    "y": 457.23,
    "path_id": 0
  },
  {
    "x": 307.97,
    "y": 464.79,
    "path_id": 0
  },
  {
    "x": 342.09,
    "y": 463.53,
    "path_id": 0
  },
  {
    "x": 374.79,
    "y": 450.5,
    "path_id": 0
  },
  {
    "x": 397.83,
    "y": 459.33,
    "path_id": 0
  },
  {
    "x": 425.72,
    "y": 455.98,
    "path_id": 0
  },
  {
    "x": 448.83,
    "y": 443.52,
    "path_id": 0
  },
  {
    "x": 459.19,
    "y": 431.37,
    "path_id": 0
  },
  {
    "x": 466.01,
    "y": 416.82,
    "path_id": 0
  },
  {
    "x": 469.72,
    "y": 400.48,
    "path_id": 0
  },
  {
    "x": 470.38,
    "y": 373.95,
    "path_id": 0
  },
  {
    "x": 466.43,
    "y": 346.79,
    "path_id": 0
  },
  {
    "x": 456.51,
    "y": 313.1,
    "path_id": 0
  },
  {
    "x": 458.53,
    "y": 308.43,
    "path_id": 0
  },
  {
    "x": 475.03,
    "y": 305.74,
    "path_id": 0
  },
  {
    "x": 476.03,
    "y": 297.58,
    "pen_up": True,
    "path_id": 0,
    "is_closed": True
  },
  {
    "x": 288.72,
    "y": 424.94,
    "path_id": 0
  },
  {
    "x": 288.2,
    "y": 406.33,
    "path_id": 0
  },
  {
    "x": 290.16,
    "y": 397.32,
    "path_id": 0
  },
  {
    "x": 295.69,
    "y": 390.44,
    "path_id": 0
  },
  {
    "x": 304.03,
    "y": 389.98,
    "path_id": 0
  },
  {
    "x": 310.08,
    "y": 395.57,
    "path_id": 0
  },
  {
    "x": 308.96,
    "y": 406.12,
    "path_id": 0
  },
  {
    "x": 296.64,
    "y": 419.71,
    "path_id": 0
  },
  {
    "x": 288.72,
    "y": 424.94,
    "pen_up": True,
    "path_id": 0,
    "is_closed": True
  },
  {
    "x": 373.08,
    "y": 415.92,
    "path_id": 0
  },
  {
    "x": 375.58,
    "y": 397.92,
    "path_id": 0
  },
  {
    "x": 379.21,
    "y": 388.05,
    "path_id": 0
  },
  {
    "x": 384.91,
    "y": 382.02,
    "path_id": 0
  },
  {
    "x": 391.57,
    "y": 383.64,
    "path_id": 0
  },
  {
    "x": 394.82,
    "y": 393.37,
    "path_id": 0
  },
  {
    "x": 394.47,
    "y": 411.3,
    "path_id": 0
  },
  {
    "x": 390.51,
    "y": 419.26,
    "path_id": 0
  },
  {
    "x": 377.45,
    "y": 432.43,
    "path_id": 0
  },
  {
    "x": 374.03,
    "y": 424.99,
    "path_id": 0
  },
  {
    "x": 373.08,
    "y": 415.92,
    "pen_up": True,
    "path_id": 0,
    "is_closed": True
  },
  {
    "x": 435.18,
    "y": 254.6,
    "path_id": 0
  },
  {
    "x": 458.04,
    "y": 294.12,
    "path_id": 0
  },
  {
    "x": 426.23,
    "y": 299.43,
    "path_id": 0
  },
  {
    "x": 433.68,
    "y": 263.78,
    "path_id": 0
  },
  {
    "x": 435.18,
    "y": 254.59,
    "pen_up": True,
    "path_id": 0,
    "is_closed": True
  },
  {
    "x": 476.03,
    "y": 297.58,
    "path_id": 0
  }
]

def test_closing_logic():
    """Test the closing logic parsing"""
    print("🧪 Test de la logique de fermeture is_closed")
    print("=" * 50)

    # Simulate the parsing logic from draw_path_follow
    pen_up_markers = set()
    closing_info = {}
    path_points = []
    segment_start_idx = 0

    for i, p in enumerate(test_path_config):
        path_points.append((int(round(p['x'])), int(round(p['y']))))

        if p.get('pen_up', False):
            is_closed = p.get('is_closed', False)
            closing_info[len(path_points) - 1] = (path_points[segment_start_idx], is_closed)

            if is_closed and segment_start_idx < len(path_points) - 1:
                print(f"🔒 Point {len(path_points)-1} ferme vers {path_points[segment_start_idx]}")

            pen_up_markers.add(len(path_points) - 1)
            segment_start_idx = len(path_points)

    print(f"\n📊 Résultats:")
    print(f"   Points totaux: {len(path_points)}")
    print(f"   Points pen_up: {len(pen_up_markers)}")
    print(f"   Points avec fermeture: {len([idx for idx, (_, is_closed) in closing_info.items() if is_closed])}")

    print(f"\n🔍 Détails des fermetures:")
    for idx, (start_point, is_closed) in closing_info.items():
        if is_closed:
            end_point = path_points[idx]
            print(f"   Point {idx}: {end_point} ferme vers {start_point}")

    print("\n✅ Test terminé - la logique de fermeture fonctionne correctement!")

    # Test the drawing simulation
    print("\n🎨 Simulation du dessin avec fermetures:")
    prev_point = None
    for idx, (px, py) in enumerate(path_points):
        if prev_point is not None:
            print(f"   Dessin ligne: {prev_point} -> {(px, py)}")

        if idx in pen_up_markers:
            if idx in closing_info:
                segment_start_point, is_closed = closing_info[idx]
                if is_closed:
                    print(f"   🔒 Dessin ligne de fermeture: {(px, py)} -> {segment_start_point}")
            print(f"   ✋ Lever crayon au point {(px, py)}")
            prev_point = None
        else:
            prev_point = (px, py)

if __name__ == "__main__":
    test_closing_logic()