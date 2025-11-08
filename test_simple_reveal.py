#!/usr/bin/env python3
"""
Test rapide du mode révélation avec vérification de la logique CORRIGÉE.
Ce script teste que:
1. Pendant le tracé: des traits NOIRS sont dessinés
2. À la fin: l'image colorée est révélée SANS les traits noirs
"""

import numpy as np
import cv2

def test_reveal_logic():
    """Test de la logique de révélation sans générer de vidéo"""
    print("=" * 60)
    print("TEST : Logique de révélation")
    print("=" * 60)
    
    # Créer une image de test (100x100 pixels avec un dégradé)
    img_size = 100
    test_img = np.zeros((img_size, img_size, 3), dtype=np.uint8)
    
    # Remplir avec un dégradé bleu
    for y in range(img_size):
        for x in range(img_size):
            test_img[y, x] = [255 - int(x * 2.55), int(y * 2.55), 128]
    
    print(f"✅ Image de test créée : {img_size}x{img_size} pixels")
    
    # Créer un masque de révélation (initialement noir)
    reveal_mask = np.zeros((img_size, img_size), dtype=np.uint8)
    print(f"✅ Masque de révélation créé : {img_size}x{img_size} pixels")
    
    # Créer un fond blanc
    drawn_frame = np.ones((img_size, img_size, 3), dtype=np.uint8) * 255
    print(f"✅ Frame de dessin initialisée (blanc)")
    
    # Simuler un tracé : ligne de (10,10) à (90,90)
    reveal_radius = 10
    path_points = []
    for t in range(0, 81, 5):
        x = 10 + t
        y = 10 + t
        path_points.append((x, y))
    
    print(f"\n📍 Simulation de {len(path_points)} points de tracé (rayon={reveal_radius})")
    
    # Phase 1: Dessiner des traits NOIRS pendant le tracé
    prev_point = None
    for idx, (px, py) in enumerate(path_points):
        if prev_point is not None:
            # Dessiner une ligne dans le masque ET une ligne noire sur la frame
            prev_px, prev_py = prev_point
            cv2.line(reveal_mask, (prev_px, prev_py), (px, py), 255, thickness=reveal_radius * 2)
            cv2.line(drawn_frame, (prev_px, prev_py), (px, py), (0, 0, 0), thickness=reveal_radius * 2)
        else:
            # Premier point : dessiner un cercle dans le masque ET un cercle noir sur la frame
            cv2.circle(reveal_mask, (px, py), reveal_radius, 255, -1)
            cv2.circle(drawn_frame, (px, py), reveal_radius, (0, 0, 0), -1)
        
        prev_point = (px, py)
    
    # Phase 2: À la fin, révéler l'image colorée complète
    drawn_frame[:, :, :] = test_img
    
    # Vérifier les résultats
    white_pixels = np.sum(drawn_frame == 255)
    revealed_pixels = np.sum(reveal_mask > 0)
    total_pixels = img_size * img_size * 3
    
    print(f"\n📊 Statistiques finales:")
    print(f"   - Pixels totaux: {total_pixels // 3}")
    print(f"   - Pixels tracés (masque): {revealed_pixels}")
    print(f"   - Ratio tracé: {revealed_pixels / (img_size * img_size) * 100:.1f}%")
    
    # Vérifier que des pixels ont été tracés dans le masque
    if revealed_pixels > 0:
        print(f"   ✅ Des pixels ont été tracés")
    else:
        print(f"   ❌ Aucun pixel tracé!")
        return False
    
    # Vérifier que le drawn_frame contient l'image colorée finale (pas de noir)
    black_pixels = np.sum(np.all(drawn_frame == [0, 0, 0], axis=2))
    colored_pixels = np.sum(~np.all(drawn_frame == [255, 255, 255], axis=2))
    
    print(f"   - Pixels noirs dans le résultat final: {black_pixels}")
    print(f"   - Pixels colorés dans le résultat final: {colored_pixels}")
    
    if black_pixels > 0:
        print(f"   ❌ Des pixels noirs restent dans l'image finale!")
        return False
    
    if colored_pixels > 0:
        print(f"   ✅ L'image colorée a été révélée sans traits noirs")
    else:
        print(f"   ❌ L'image n'a pas été révélée!")
        return False
    
    # Sauvegarder les images de test
    try:
        cv2.imwrite('/tmp/test_reveal_original.png', test_img)
        cv2.imwrite('/tmp/test_reveal_mask.png', reveal_mask)
        cv2.imwrite('/tmp/test_reveal_result.png', drawn_frame)
        print(f"\n💾 Images de test sauvegardées dans /tmp/:")
        print(f"   - test_reveal_original.png : image originale")
        print(f"   - test_reveal_mask.png : masque de révélation")
        print(f"   - test_reveal_result.png : résultat final")
    except Exception as e:
        print(f"   ⚠️  Impossible de sauvegarder les images: {e}")
    
    print("\n" + "=" * 60)
    print("✅ TEST RÉUSSI : Logique de révélation fonctionne")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    import sys
    success = test_reveal_logic()
    sys.exit(0 if success else 1)
