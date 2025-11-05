"""
Test des algorithmes avancés de gestion des contours SVG

Ce script teste les nouveaux algorithmes implémentés pour améliorer
la qualité des contours et des animations SVG.
"""

import os
import sys
import numpy as np
import cv2

# Import depuis le module docs avec gestion d'erreur
try:
    from docs.svg_contour_algorithms import (
        detect_edges_sobel,
        detect_edges_laplacian_of_gaussian,
        chaikin_smooth,
        catmull_rom_spline,
        visvalingam_whyatt_simplify,
        adaptive_sampling,
        apply_morphological_operations,
        non_maximum_suppression,
        adaptive_gaussian_blur,
        improve_contour_quality
    )
except ImportError:
    # Fallback pour exécution depuis différents répertoires
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))
    from svg_contour_algorithms import (
        detect_edges_sobel,
        detect_edges_laplacian_of_gaussian,
        chaikin_smooth,
        catmull_rom_spline,
        visvalingam_whyatt_simplify,
        adaptive_sampling,
        apply_morphological_operations,
        non_maximum_suppression,
        adaptive_gaussian_blur,
        improve_contour_quality
    )


def test_edge_detection():
    """Test des algorithmes de détection de contours."""
    print("\n" + "="*60)
    print("TEST 1: Détection de Contours Avancée")
    print("="*60)
    
    # Créer une image test
    img = np.ones((200, 200), dtype=np.uint8) * 255
    cv2.circle(img, (100, 100), 50, 0, -1)
    
    # Test Sobel
    print("\n1. Test de l'opérateur de Sobel...")
    edges_sobel = detect_edges_sobel(img, threshold=128)
    edge_pixels = np.count_nonzero(edges_sobel)
    print(f"   ✓ Détecté {edge_pixels} pixels de contour avec Sobel")
    assert edge_pixels > 0, "Aucun contour détecté avec Sobel"
    
    # Test LoG
    print("\n2. Test du Laplacian of Gaussian...")
    edges_log = detect_edges_laplacian_of_gaussian(img, sigma=1.4)
    edge_pixels = np.count_nonzero(edges_log)
    print(f"   ✓ Détecté {edge_pixels} pixels de contour avec LoG")
    assert edge_pixels > 0, "Aucun contour détecté avec LoG"
    
    print("\n✅ TEST 1 RÉUSSI")
    return True


def test_smoothing_algorithms():
    """Test des algorithmes de lissage."""
    print("\n" + "="*60)
    print("TEST 2: Algorithmes de Lissage")
    print("="*60)
    
    # Créer une polyligne simple (carré)
    points = [
        {"x": 0, "y": 0},
        {"x": 100, "y": 0},
        {"x": 100, "y": 100},
        {"x": 0, "y": 100}
    ]
    
    print(f"\n1. Points originaux: {len(points)} points")
    
    # Test Chaikin
    print("\n2. Test du lissage de Chaikin...")
    smoothed_chaikin = chaikin_smooth(points, iterations=2)
    print(f"   ✓ Après Chaikin: {len(smoothed_chaikin)} points")
    assert len(smoothed_chaikin) > len(points), "Chaikin devrait augmenter le nombre de points"
    
    # Test Catmull-Rom
    print("\n3. Test de l'interpolation Catmull-Rom...")
    if len(points) >= 4:
        smoothed_catmull = catmull_rom_spline(points, num_samples=5)
        print(f"   ✓ Après Catmull-Rom: {len(smoothed_catmull)} points")
        assert len(smoothed_catmull) > len(points), "Catmull-Rom devrait augmenter le nombre de points"
    else:
        print("   ⊘ Pas assez de points pour Catmull-Rom (besoin de 4+)")
    
    print("\n✅ TEST 2 RÉUSSI")
    return True


def test_simplification_algorithms():
    """Test des algorithmes de simplification."""
    print("\n" + "="*60)
    print("TEST 3: Algorithmes de Simplification")
    print("="*60)
    
    # Créer une polyligne avec beaucoup de points
    points = []
    for i in range(100):
        angle = 2 * np.pi * i / 100
        x = int(100 + 50 * np.cos(angle))
        y = int(100 + 50 * np.sin(angle))
        points.append({"x": x, "y": y})
    
    print(f"\n1. Points originaux: {len(points)} points")
    
    # Test Visvalingam-Whyatt
    print("\n2. Test de la simplification Visvalingam-Whyatt...")
    target_points = 30
    simplified = visvalingam_whyatt_simplify(points, target_points)
    print(f"   ✓ Simplifié à {len(simplified)} points (cible: {target_points})")
    assert len(simplified) <= target_points + 5, "Trop de points après simplification"
    assert len(simplified) > 0, "Tous les points ont été supprimés"
    
    print("\n✅ TEST 3 RÉUSSI")
    return True


def test_adaptive_sampling():
    """Test de l'échantillonnage adaptatif."""
    print("\n" + "="*60)
    print("TEST 4: Échantillonnage Adaptatif")
    print("="*60)
    
    # Créer une courbe avec zones droites et courbes
    points = []
    # Ligne droite
    for i in range(50):
        points.append({"x": i * 2, "y": 100})
    # Courbe
    for i in range(50):
        angle = np.pi * i / 50
        x = int(100 + 50 * np.cos(angle))
        y = int(100 + 50 * np.sin(angle))
        points.append({"x": x, "y": y})
    
    print(f"\n1. Points originaux: {len(points)} points")
    
    # Test échantillonnage adaptatif
    print("\n2. Test de l'échantillonnage adaptatif...")
    sampled = adaptive_sampling(points, min_distance=2.0, max_distance=10.0)
    print(f"   ✓ Échantillonné à {len(sampled)} points")
    print(f"   Réduction: {(1 - len(sampled)/len(points))*100:.1f}%")
    assert len(sampled) < len(points), "L'échantillonnage devrait réduire les points"
    
    print("\n✅ TEST 4 RÉUSSI")
    return True


def test_morphological_operations():
    """Test des opérations morphologiques."""
    print("\n" + "="*60)
    print("TEST 5: Opérations Morphologiques")
    print("="*60)
    
    # Créer une image binaire avec bruit
    img = np.ones((200, 200), dtype=np.uint8) * 255
    cv2.circle(img, (100, 100), 50, 0, -1)
    
    # Ajouter du bruit
    noise_points = np.random.randint(0, 200, (100, 2))
    for pt in noise_points:
        img[pt[0], pt[1]] = 0
    
    print("\n1. Image avec bruit créée")
    original_black_pixels = np.count_nonzero(img == 0)
    print(f"   Pixels noirs originaux: {original_black_pixels}")
    
    # Test closing (fermer les trous)
    print("\n2. Test du closing morphologique...")
    closed = apply_morphological_operations(img, 'close', kernel_size=3, iterations=2)
    closed_black_pixels = np.count_nonzero(closed == 0)
    print(f"   ✓ Pixels noirs après closing: {closed_black_pixels}")
    
    # Test opening (supprimer le bruit)
    print("\n3. Test de l'opening morphologique...")
    opened = apply_morphological_operations(closed, 'open', kernel_size=3, iterations=1)
    opened_black_pixels = np.count_nonzero(opened == 0)
    print(f"   ✓ Pixels noirs après opening: {opened_black_pixels}")
    
    print("\n✅ TEST 5 RÉUSSI")
    return True


def test_gaussian_blur():
    """Test du flou gaussien adaptatif."""
    print("\n" + "="*60)
    print("TEST 6: Flou Gaussien Adaptatif")
    print("="*60)
    
    # Créer une image avec bruit
    img = np.ones((200, 200), dtype=np.uint8) * 128
    cv2.circle(img, (100, 100), 50, 255, -1)
    
    # Ajouter du bruit gaussien
    noise = np.random.normal(0, 25, img.shape).astype(np.uint8)
    noisy_img = cv2.add(img, noise)
    
    print("\n1. Image bruitée créée")
    
    # Test flou adaptatif
    print("\n2. Test du flou gaussien adaptatif...")
    blurred = adaptive_gaussian_blur(noisy_img, sigma_small=0.5, sigma_large=2.0)
    print(f"   ✓ Flou appliqué")
    
    # Vérifier que l'image a été modifiée
    assert not np.array_equal(noisy_img, blurred), "L'image devrait être différente après flou"
    
    print("\n✅ TEST 6 RÉUSSI")
    return True


def test_full_pipeline():
    """Test du pipeline complet d'amélioration."""
    print("\n" + "="*60)
    print("TEST 7: Pipeline Complet d'Amélioration")
    print("="*60)
    
    # Créer des points de test
    points = []
    for i in range(100):
        angle = 2 * np.pi * i / 100
        x = int(100 + 50 * np.cos(angle) + np.random.randint(-2, 3))
        y = int(100 + 50 * np.sin(angle) + np.random.randint(-2, 3))
        points.append({"x": x, "y": y})
    
    print(f"\n1. Points originaux: {len(points)} points (avec bruit)")
    
    # Test pipeline complet
    print("\n2. Application du pipeline complet...")
    improved = improve_contour_quality(
        points,
        smooth_iterations=2,
        simplify_target=50,
        use_spline=False
    )
    
    print(f"\n3. Résultat:")
    print(f"   Points finaux: {len(improved)}")
    print(f"   Réduction: {(1 - len(improved)/len(points))*100:.1f}%")
    
    assert len(improved) > 0, "Aucun point après amélioration"
    assert len(improved) <= 60, "Trop de points après simplification"
    
    print("\n✅ TEST 7 RÉUSSI")
    return True


def run_all_tests():
    """Exécute tous les tests."""
    print("\n" + "="*60)
    print("TESTS DES ALGORITHMES DE CONTOURS SVG AVANCÉS")
    print("="*60)
    
    tests = [
        ("Détection de Contours", test_edge_detection),
        ("Algorithmes de Lissage", test_smoothing_algorithms),
        ("Simplification", test_simplification_algorithms),
        ("Échantillonnage Adaptatif", test_adaptive_sampling),
        ("Opérations Morphologiques", test_morphological_operations),
        ("Flou Gaussien Adaptatif", test_gaussian_blur),
        ("Pipeline Complet", test_full_pipeline)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"\n❌ ÉCHEC: {test_name}")
            print(f"   Erreur: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*60)
    print("RÉSUMÉ DES TESTS")
    print("="*60)
    print(f"Tests réussis: {passed}/{len(tests)}")
    print(f"Tests échoués: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 TOUS LES TESTS ONT RÉUSSI!")
        return True
    else:
        print(f"\n⚠️  {failed} test(s) ont échoué")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
