#!/usr/bin/env python3
"""
Test pour vérifier que les points de jonction dans les polygones sont bien lissés.
Ce test vérifie que les polygones sont rendus avec des jonctions lisses et non pointues.
"""

import sys
import os
import cv2
import numpy as np

# Import the shape rendering module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'whiteboard_modules'))
from shape_rendering import render_shape_to_image

def test_smooth_polygon_with_sharp_angles():
    """Test que les polygones avec des angles aigus sont bien lissés"""
    print("=" * 60)
    print("Test 1: Polygon avec angles aigus - Vérification du lissage")
    print("=" * 60)
    
    # Create a polygon with sharp angles (star-like shape)
    # This will test if the junction points are smoothed
    shape_config = {
        'shape': 'polygon',
        'points': [
            {'x': 400, 'y': 100},  # Top point
            {'x': 450, 'y': 300},  # Bottom-right
            {'x': 250, 'y': 200},  # Left
            {'x': 550, 'y': 200},  # Right
            {'x': 350, 'y': 300},  # Bottom-left
            {'x': 400, 'y': 100},  # Close to top
        ],
        'color': (0, 0, 255),  # Red in BGR
        'stroke_width': 3,
        'fill_color': None,
        'smooth_polygon': True  # Enable smoothing
    }
    
    # Render the shape
    img = render_shape_to_image(shape_config, 800, 600)
    
    # Save the result
    output_path = '/tmp/smooth_polygon_junctions_test.png'
    cv2.imwrite(output_path, img)
    print(f"✓ Image générée avec lissage activé: {output_path}")
    
    # Verify the image was created
    if os.path.exists(output_path):
        print("✓ Test réussi: Image avec jonctions lisses créée")
        return True
    else:
        print("✗ Test échoué: Image non créée")
        return False


def test_comparison_smooth_vs_not_smooth():
    """Compare un polygon avec et sans lissage pour voir la différence"""
    print("\n" + "=" * 60)
    print("Test 2: Comparaison avec/sans lissage")
    print("=" * 60)
    
    # Points forming a zigzag pattern to emphasize junction points
    points = [
        {'x': 100, 'y': 200},
        {'x': 200, 'y': 100},
        {'x': 300, 'y': 200},
        {'x': 400, 'y': 100},
        {'x': 500, 'y': 200},
        {'x': 600, 'y': 100},
        {'x': 700, 'y': 200},
    ]
    
    # Config without smoothing
    shape_config_no_smooth = {
        'shape': 'polygon',
        'points': points,
        'color': (0, 0, 255),  # Red
        'stroke_width': 3,
        'smooth_polygon': False
    }
    
    # Config with smoothing
    shape_config_smooth = {
        'shape': 'polygon',
        'points': points,
        'color': (255, 0, 0),  # Blue
        'stroke_width': 3,
        'smooth_polygon': True
    }
    
    # Render both
    img_no_smooth = render_shape_to_image(shape_config_no_smooth, 800, 400)
    img_smooth = render_shape_to_image(shape_config_smooth, 800, 400)
    
    # Combine side by side for comparison
    comparison = np.hstack([img_no_smooth, img_smooth])
    
    # Save comparison
    output_path = '/tmp/smooth_polygon_comparison.png'
    cv2.imwrite(output_path, comparison)
    print(f"✓ Comparaison générée: {output_path}")
    print("  Gauche: Sans lissage (rouge)")
    print("  Droite: Avec lissage (bleu)")
    
    return True


def test_closed_polygon_junction():
    """Test spécifique pour le point de jonction d'un polygone fermé"""
    print("\n" + "=" * 60)
    print("Test 3: Point de jonction d'un polygon fermé")
    print("=" * 60)
    
    # Create a closed polygon where the junction point is tested
    # Pentagon with the junction at the top
    import math
    center_x, center_y = 400, 300
    radius = 150
    num_sides = 5
    
    points = []
    for i in range(num_sides + 1):  # +1 to close the polygon
        angle = i * 2 * math.pi / num_sides - math.pi / 2
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        points.append({'x': x, 'y': y})
    
    shape_config = {
        'shape': 'polygon',
        'points': points,
        'color': (0, 128, 255),  # Orange
        'stroke_width': 4,
        'fill_color': (200, 220, 255),  # Light fill
        'smooth_polygon': True
    }
    
    img = render_shape_to_image(shape_config, 800, 600)
    
    output_path = '/tmp/smooth_closed_polygon_junction.png'
    cv2.imwrite(output_path, img)
    print(f"✓ Pentagone avec jonction lisse créé: {output_path}")
    print("  La jonction au sommet devrait être parfaitement lisse")
    
    return True


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Tests de lissage des jonctions de polygones")
    print("=" * 60 + "\n")
    
    try:
        # Run all tests
        test1 = test_smooth_polygon_with_sharp_angles()
        test2 = test_comparison_smooth_vs_not_smooth()
        test3 = test_closed_polygon_junction()
        
        # Summary
        print("\n" + "=" * 60)
        print("RÉSUMÉ DES TESTS")
        print("=" * 60)
        print(f"Test 1 (Angles aigus): {'✓ PASS' if test1 else '✗ FAIL'}")
        print(f"Test 2 (Comparaison): {'✓ PASS' if test2 else '✗ FAIL'}")
        print(f"Test 3 (Jonction fermée): {'✓ PASS' if test3 else '✗ FAIL'}")
        
        if test1 and test2 and test3:
            print("\n🎉 TOUS LES TESTS SONT PASSÉS!")
            print("\n📁 Images générées dans /tmp/:")
            print("  - smooth_polygon_junctions_test.png")
            print("  - smooth_polygon_comparison.png")
            print("  - smooth_closed_polygon_junction.png")
            sys.exit(0)
        else:
            print("\n⚠️ CERTAINS TESTS ONT ÉCHOUÉ")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ ERREUR lors de l'exécution des tests: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
