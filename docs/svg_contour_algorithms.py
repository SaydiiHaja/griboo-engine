"""
SVG Contour Advanced Algorithms

Ce module contient les algorithmes avancés pour améliorer la gestion des contours SVG
et l'animation. Il implémente les techniques décrites dans le guide complet des algorithmes.

Algorithmes implémentés:
1. Détection d'edges: Sobel, Laplacian of Gaussian (LoG), Canny amélioré
2. Lissage: Chaikin's corner cutting, Catmull-Rom splines
3. Simplification: Douglas-Peucker, Visvalingam-Whyatt
4. Optimisation: Non-maximum suppression, morphological operations
5. Interpolation: Bézier cubique, adaptive sampling
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import math


def detect_edges_sobel(image: np.ndarray, threshold: int = 128) -> np.ndarray:
    """
    Détecte les contours en utilisant l'opérateur de Sobel.
    
    L'opérateur de Sobel calcule le gradient d'intensité dans les directions X et Y.
    C'est plus rapide que Canny mais peut produire des contours épais.
    
    Args:
        image: Image en niveaux de gris
        threshold: Seuil pour la magnitude du gradient (0-255)
        
    Returns:
        Image binaire des contours détectés
    """
    # Calculer les gradients dans les directions X et Y
    sobel_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
    
    # Calculer la magnitude du gradient
    magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
    
    # Normaliser à 0-255 avec protection contre division par zéro
    max_magnitude = np.max(magnitude)
    if max_magnitude > 0:
        magnitude = np.uint8(255 * magnitude / max_magnitude)
    else:
        magnitude = np.zeros_like(magnitude, dtype=np.uint8)
    
    # Appliquer un seuil
    _, edges = cv2.threshold(magnitude, threshold, 255, cv2.THRESH_BINARY)
    
    return edges


def detect_edges_laplacian_of_gaussian(image: np.ndarray, sigma: float = 1.4) -> np.ndarray:
    """
    Détecte les contours en utilisant le Laplacien de la Gaussienne (LoG).
    
    Combine le flou gaussien et la détection de contours Laplacienne en une seule passe.
    Détecte les passages par zéro qui correspondent aux contours.
    
    Args:
        image: Image en niveaux de gris
        sigma: Écart-type pour le flou gaussien
        
    Returns:
        Image binaire des contours détectés
    """
    # Appliquer un flou gaussien
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)
    
    # Appliquer le Laplacien
    laplacian = cv2.Laplacian(blurred, cv2.CV_64F)
    
    # Trouver les passages par zéro (contours)
    edges = np.uint8(np.abs(laplacian))
    
    # Normaliser et appliquer un seuil
    edges = cv2.normalize(edges, None, 0, 255, cv2.NORM_MINMAX)
    _, edges = cv2.threshold(edges, 20, 255, cv2.THRESH_BINARY)
    
    return edges


def chaikin_smooth(points: List[Dict[str, int]], iterations: int = 2, 
                   preserve_pen_up: bool = True) -> List[Dict[str, int]]:
    """
    Applique l'algorithme de lissage de Chaikin (corner cutting).
    
    Cet algorithme crée des courbes plus douces en coupant itérativement les coins.
    Chaque segment AB est remplacé par deux segments plus courts: de Q (1/4 de AB) 
    à R (3/4 de AB).
    
    Args:
        points: Liste de points {"x": x, "y": y, "pen_up": bool}
        iterations: Nombre d'itérations de lissage
        preserve_pen_up: Préserver les marqueurs pen_up
        
    Returns:
        Liste de points lissés
    """
    if len(points) < 3:
        return points
    
    # Séparer les segments sur les marqueurs pen_up
    segments = []
    current_segment = []
    
    for point in points:
        current_segment.append(point)
        if preserve_pen_up and point.get('pen_up', False):
            segments.append(current_segment)
            current_segment = []
    
    if current_segment:
        segments.append(current_segment)
    
    # Lisser chaque segment indépendamment
    smoothed_segments = []
    for segment in segments:
        if len(segment) < 3:
            smoothed_segments.append(segment)
            continue
        
        # Convertir en liste simple de coordonnées
        coords = [(p['x'], p['y']) for p in segment]
        
        # Appliquer Chaikin
        for _ in range(iterations):
            new_coords = []
            for i in range(len(coords) - 1):
                p0 = coords[i]
                p1 = coords[i + 1]
                
                # Point Q à 1/4 du segment
                q = (
                    int(0.75 * p0[0] + 0.25 * p1[0]),
                    int(0.75 * p0[1] + 0.25 * p1[1])
                )
                
                # Point R à 3/4 du segment
                r = (
                    int(0.25 * p0[0] + 0.75 * p1[0]),
                    int(0.25 * p0[1] + 0.75 * p1[1])
                )
                
                new_coords.extend([q, r])
            
            coords = new_coords
        
        # Convertir en format de points
        smoothed = [{"x": x, "y": y} for x, y in coords]
        
        # Préserver le marqueur pen_up sur le dernier point
        if preserve_pen_up and segment[-1].get('pen_up', False):
            smoothed[-1]['pen_up'] = True
        
        smoothed_segments.append(smoothed)
    
    # Recombiner tous les segments
    result = []
    for segment in smoothed_segments:
        result.extend(segment)
    
    return result


def catmull_rom_spline(points: List[Dict[str, int]], num_samples: int = 10,
                       preserve_pen_up: bool = True) -> List[Dict[str, int]]:
    """
    Applique une interpolation spline Catmull-Rom pour des courbes très douces.
    
    Les splines Catmull-Rom passent par tous les points de contrôle et créent
    des courbes C1-continues (tangentes continues).
    
    Args:
        points: Liste de points {"x": x, "y": y, "pen_up": bool}
        num_samples: Nombre d'échantillons entre chaque paire de points
        preserve_pen_up: Préserver les marqueurs pen_up
        
    Returns:
        Liste de points interpolés
    """
    if len(points) < 4:
        return points
    
    # Séparer les segments sur les marqueurs pen_up
    segments = []
    current_segment = []
    
    for point in points:
        current_segment.append(point)
        if preserve_pen_up and point.get('pen_up', False):
            segments.append(current_segment)
            current_segment = []
    
    if current_segment:
        segments.append(current_segment)
    
    # Interpoler chaque segment
    interpolated_segments = []
    for segment in segments:
        if len(segment) < 4:
            interpolated_segments.append(segment)
            continue
        
        coords = [(p['x'], p['y']) for p in segment]
        interpolated = []
        
        # Ajouter le premier point
        interpolated.append(coords[0])
        
        # Interpoler entre les points
        for i in range(len(coords) - 1):
            # Obtenir 4 points de contrôle
            p0 = coords[max(0, i - 1)]
            p1 = coords[i]
            p2 = coords[min(len(coords) - 1, i + 1)]
            p3 = coords[min(len(coords) - 1, i + 2)]
            
            # Interpoler entre p1 et p2
            for t in np.linspace(0, 1, num_samples, endpoint=False):
                t2 = t * t
                t3 = t2 * t
                
                # Formule de Catmull-Rom
                x = 0.5 * (
                    (2 * p1[0]) +
                    (-p0[0] + p2[0]) * t +
                    (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 +
                    (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3
                )
                
                y = 0.5 * (
                    (2 * p1[1]) +
                    (-p0[1] + p2[1]) * t +
                    (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 +
                    (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3
                )
                
                interpolated.append((int(x), int(y)))
        
        # Ajouter le dernier point
        interpolated.append(coords[-1])
        
        # Convertir en format de points
        result_segment = [{"x": x, "y": y} for x, y in interpolated]
        
        # Préserver le marqueur pen_up
        if preserve_pen_up and segment[-1].get('pen_up', False):
            result_segment[-1]['pen_up'] = True
        
        interpolated_segments.append(result_segment)
    
    # Recombiner tous les segments
    result = []
    for segment in interpolated_segments:
        result.extend(segment)
    
    return result


def _triangle_area(p1: Tuple[int, int], p2: Tuple[int, int], 
                   p3: Tuple[int, int]) -> float:
    """Calcule l'aire d'un triangle formé par trois points."""
    return abs(
        (p2[0] - p1[0]) * (p3[1] - p1[1]) - 
        (p3[0] - p1[0]) * (p2[1] - p1[1])
    ) / 2.0


def visvalingam_whyatt_simplify(points: List[Dict[str, int]], 
                                target_points: int) -> List[Dict[str, int]]:
    """
    Simplifie un contour en utilisant l'algorithme de Visvalingam-Whyatt.
    
    Cet algorithme supprime progressivement les points ayant la plus petite
    "aire effective" (aire du triangle formé avec les voisins).
    
    Args:
        points: Liste de points {"x": x, "y": y, "pen_up": bool}
        target_points: Nombre cible de points à conserver
        
    Returns:
        Liste de points simplifiés
    """
    if len(points) <= target_points:
        return points
    
    # Convertir en liste modifiable
    working_points = [(p['x'], p['y'], p.get('pen_up', False)) for p in points]
    
    # Continuer à supprimer des points jusqu'à atteindre la cible
    while len(working_points) > target_points:
        min_area = float('inf')
        min_idx = 1  # Ne pas supprimer le premier ou le dernier point
        
        # Trouver le point avec la plus petite aire effective
        for i in range(1, len(working_points) - 1):
            # Ne pas supprimer les points avec pen_up
            if working_points[i][2]:
                continue
            
            area = _triangle_area(
                working_points[i-1][:2],
                working_points[i][:2],
                working_points[i+1][:2]
            )
            
            if area < min_area:
                min_area = area
                min_idx = i
        
        # Supprimer le point avec l'aire minimale
        working_points.pop(min_idx)
    
    # Convertir en format de retour
    result = []
    for x, y, pen_up in working_points:
        point = {"x": x, "y": y}
        if pen_up:
            point['pen_up'] = True
        result.append(point)
    
    return result


def _calculate_curvature(p0: Tuple[int, int], p1: Tuple[int, int], 
                         p2: Tuple[int, int]) -> float:
    """Calcule la courbure en un point (angle entre segments)."""
    # Vecteurs
    v1 = (p1[0] - p0[0], p1[1] - p0[1])
    v2 = (p2[0] - p1[0], p2[1] - p1[1])
    
    # Produit scalaire et magnitudes
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
    mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
    
    if mag1 == 0 or mag2 == 0:
        return 0
    
    # Angle entre vecteurs (courbure)
    cos_angle = dot / (mag1 * mag2)
    cos_angle = max(-1.0, min(1.0, cos_angle))  # Clamp
    angle = math.acos(cos_angle)
    
    return angle


def _distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    """Distance euclidienne entre deux points."""
    return math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)


def adaptive_sampling(points: List[Dict[str, int]], 
                     min_distance: float = 2.0,
                     max_distance: float = 10.0,
                     curvature_threshold: float = 0.1) -> List[Dict[str, int]]:
    """
    Échantillonnage adaptatif basé sur la courbure locale.
    
    Garde plus de points dans les zones de forte courbure et moins dans
    les zones droites.
    
    Args:
        points: Liste de points {"x": x, "y": y, "pen_up": bool}
        min_distance: Distance minimale entre points (zones courbes)
        max_distance: Distance maximale entre points (zones droites)
        curvature_threshold: Seuil de courbure pour l'échantillonnage dense
        
    Returns:
        Liste de points échantillonnés adaptivement
    """
    if len(points) < 3:
        return points
    
    result = [points[0]]  # Toujours garder le premier point
    
    for i in range(1, len(points) - 1):
        prev_point = (result[-1]['x'], result[-1]['y'])
        curr_point = (points[i]['x'], points[i]['y'])
        next_point = (points[i + 1]['x'], points[i + 1]['y'])
        
        # Calculer la courbure
        curvature = _calculate_curvature(prev_point, curr_point, next_point)
        
        # Calculer la distance depuis le dernier point gardé
        dist = _distance(prev_point, curr_point)
        
        # Décider si on garde le point
        keep_point = False
        
        # Toujours garder les points pen_up
        if points[i].get('pen_up', False):
            keep_point = True
        # Garder si courbure élevée et distance min respectée
        elif curvature > curvature_threshold and dist >= min_distance:
            keep_point = True
        # Garder si distance max atteinte
        elif dist >= max_distance:
            keep_point = True
        
        if keep_point:
            result.append(points[i])
    
    # Toujours garder le dernier point
    result.append(points[-1])
    
    return result


def apply_morphological_operations(image: np.ndarray, 
                                   operation: str = 'close',
                                   kernel_size: int = 3,
                                   iterations: int = 1) -> np.ndarray:
    """
    Applique des opérations morphologiques pour nettoyer les contours.
    
    Args:
        image: Image binaire
        operation: Type d'opération ('open', 'close', 'dilate', 'erode', 'gradient')
        kernel_size: Taille de l'élément structurant
        iterations: Nombre d'itérations
        
    Returns:
        Image traitée
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    if operation == 'open':
        result = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel, iterations=iterations)
    elif operation == 'close':
        result = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    elif operation == 'dilate':
        result = cv2.dilate(image, kernel, iterations=iterations)
    elif operation == 'erode':
        result = cv2.erode(image, kernel, iterations=iterations)
    elif operation == 'gradient':
        result = cv2.morphologyEx(image, cv2.MORPH_GRADIENT, kernel)
    else:
        result = image
    
    return result


def non_maximum_suppression(magnitude: np.ndarray, 
                            direction: np.ndarray) -> np.ndarray:
    """
    Suppression des non-maximums pour affiner les contours à 1 pixel.
    
    Garde seulement les pixels qui sont des maximums locaux dans la
    direction du gradient.
    
    Args:
        magnitude: Magnitude du gradient
        direction: Direction du gradient (en radians)
        
    Returns:
        Image avec contours affinés
    """
    height, width = magnitude.shape
    result = np.zeros_like(magnitude)
    
    # Convertir les angles en degrés
    angle = direction * 180.0 / np.pi
    angle[angle < 0] += 180
    
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            # Direction quantifiée (0, 45, 90, 135 degrés)
            a = angle[y, x]
            mag = magnitude[y, x]
            
            # Déterminer les voisins dans la direction du gradient
            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                # Horizontal (0°)
                neighbor1 = magnitude[y, x - 1]
                neighbor2 = magnitude[y, x + 1]
            elif 22.5 <= a < 67.5:
                # Diagonal / (45°)
                neighbor1 = magnitude[y - 1, x - 1]
                neighbor2 = magnitude[y + 1, x + 1]
            elif 67.5 <= a < 112.5:
                # Vertical (90°)
                neighbor1 = magnitude[y - 1, x]
                neighbor2 = magnitude[y + 1, x]
            else:  # 112.5 <= a < 157.5
                # Diagonal \ (135°)
                neighbor1 = magnitude[y - 1, x + 1]
                neighbor2 = magnitude[y + 1, x - 1]
            
            # Garder seulement si c'est un maximum local
            if mag >= neighbor1 and mag >= neighbor2:
                result[y, x] = mag
    
    return result


def adaptive_gaussian_blur(image: np.ndarray, 
                           sigma_small: float = 0.5,
                           sigma_large: float = 2.0) -> np.ndarray:
    """
    Applique un flou gaussien adaptatif avec plusieurs échelles.
    
    Combine plusieurs niveaux de flou pour une meilleure réduction du bruit
    tout en préservant les détails importants.
    
    Args:
        image: Image en niveaux de gris
        sigma_small: Petit sigma pour les détails fins
        sigma_large: Grand sigma pour les caractéristiques grossières
        
    Returns:
        Image floutée
    """
    # Appliquer le flou à différentes échelles
    blur_small = cv2.GaussianBlur(image, (0, 0), sigma_small)
    blur_large = cv2.GaussianBlur(image, (0, 0), sigma_large)
    
    # Combiner avec moyenne pondérée
    result = cv2.addWeighted(blur_small, 0.7, blur_large, 0.3, 0)
    
    return result


# Fonction principale pour améliorer les contours extraits
def improve_contour_quality(points: List[Dict[str, int]], 
                            smooth_iterations: int = 2,
                            simplify_target: Optional[int] = None,
                            use_spline: bool = False) -> List[Dict[str, int]]:
    """
    Applique une séquence d'améliorations aux contours extraits.
    
    Pipeline recommandé:
    1. Échantillonnage adaptatif
    2. Lissage (Chaikin ou Catmull-Rom)
    3. Simplification (Visvalingam-Whyatt)
    
    Args:
        points: Liste de points {"x": x, "y": y, "pen_up": bool}
        smooth_iterations: Nombre d'itérations de lissage
        simplify_target: Nombre cible de points (None = pas de simplification)
        use_spline: Utiliser Catmull-Rom au lieu de Chaikin
        
    Returns:
        Liste de points améliorés
    """
    # Étape 1: Échantillonnage adaptatif
    improved = adaptive_sampling(points)
    print(f"  📊 Échantillonnage adaptatif: {len(points)} → {len(improved)} points")
    
    # Étape 2: Lissage
    if use_spline:
        improved = catmull_rom_spline(improved, num_samples=5)
        print(f"  🌊 Lissage Catmull-Rom: {len(improved)} points")
    else:
        improved = chaikin_smooth(improved, iterations=smooth_iterations)
        print(f"  ✨ Lissage Chaikin ({smooth_iterations} iterations): {len(improved)} points")
    
    # Étape 3: Simplification si demandée
    if simplify_target and len(improved) > simplify_target:
        improved = visvalingam_whyatt_simplify(improved, simplify_target)
        print(f"  ✂️  Simplification Visvalingam-Whyatt: {len(improved)} points")
    
    return improved
