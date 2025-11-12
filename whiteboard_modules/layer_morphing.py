#!/usr/bin/env python3
"""
Layer Morphing Module - Smooth transitions between layers for Griboo Engine

This module provides layer morphing functionality including:
- Smooth transitions between two layers
- Customizable number of intermediate frames
- Support for consecutive and non-consecutive layers
"""

import numpy as np
import cv2
from typing import List, Tuple, Dict, Optional


def morph_between_layers(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int = 30,
    morph_type: str = 'blend'
) -> List[np.ndarray]:
    """
    Crée une transition morphing fluide entre deux couches.
    
    Args:
        layer1: Première couche (image de départ)
        layer2: Deuxième couche (image d'arrivée)
        num_frames: Nombre d'images intermédiaires à générer
        morph_type: Type de morphing ('blend', 'crossfade', 'dissolve')
    
    Returns:
        Liste d'images représentant la transition
    """
    # Vérifier que les deux couches ont la même taille
    if layer1.shape != layer2.shape:
        # Redimensionner layer2 pour correspondre à layer1
        layer2 = cv2.resize(layer2, (layer1.shape[1], layer1.shape[0]))
    
    morph_frames = []
    
    if morph_type == 'blend':
        # Morphing par mélange linéaire simple
        morph_frames = _morph_blend(layer1, layer2, num_frames)
    elif morph_type == 'crossfade':
        # Crossfade avec courbe ease-in-out
        morph_frames = _morph_crossfade(layer1, layer2, num_frames)
    elif morph_type == 'dissolve':
        # Dissolve avec pattern de pixels
        morph_frames = _morph_dissolve(layer1, layer2, num_frames)
    else:
        # Par défaut, utiliser le blend
        morph_frames = _morph_blend(layer1, layer2, num_frames)
    
    return morph_frames


def _morph_blend(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int
) -> List[np.ndarray]:
    """
    Morphing par mélange linéaire.
    """
    frames = []
    
    for i in range(num_frames):
        # Calculer le facteur de mélange (0 à 1)
        alpha = i / (num_frames - 1) if num_frames > 1 else 1.0
        
        # Mélanger les deux images
        frame = cv2.addWeighted(layer1, 1 - alpha, layer2, alpha, 0)
        frames.append(frame)
    
    return frames


def _morph_crossfade(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int
) -> List[np.ndarray]:
    """
    Morphing avec courbe ease-in-out pour une transition plus naturelle.
    """
    frames = []
    
    for i in range(num_frames):
        # Calculer le facteur de mélange avec ease-in-out
        t = i / (num_frames - 1) if num_frames > 1 else 1.0
        # Fonction ease-in-out: f(t) = 3t² - 2t³
        alpha = 3 * t * t - 2 * t * t * t
        
        # Mélanger les deux images
        frame = cv2.addWeighted(layer1, 1 - alpha, layer2, alpha, 0)
        frames.append(frame)
    
    return frames


def _morph_dissolve(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int
) -> List[np.ndarray]:
    """
    Morphing avec effet de dissolution progressive.
    """
    frames = []
    height, width = layer1.shape[:2]
    
    # Créer un masque aléatoire pour la dissolution
    np.random.seed(42)  # Pour des résultats reproductibles
    dissolve_order = np.random.permutation(height * width)
    
    for i in range(num_frames):
        # Calculer combien de pixels doivent être de layer2
        num_pixels_from_layer2 = int((i / (num_frames - 1) if num_frames > 1 else 1.0) * height * width)
        
        # Créer le masque pour cette frame
        mask = np.zeros((height, width), dtype=np.uint8)
        pixels_to_show = dissolve_order[:num_pixels_from_layer2]
        
        for pixel_idx in pixels_to_show:
            y = pixel_idx // width
            x = pixel_idx % width
            mask[y, x] = 255
        
        # Créer la frame en combinant les deux couches selon le masque
        frame = layer1.copy()
        frame[mask > 0] = layer2[mask > 0]
        frames.append(frame)
    
    return frames


def morph_layer_sequence(
    layers: List[np.ndarray],
    frames_per_transition: int = 30,
    morph_type: str = 'crossfade',
    hold_duration: int = 10
) -> List[np.ndarray]:
    """
    Crée une séquence morphing pour plusieurs couches consécutives.
    
    Args:
        layers: Liste de couches à morphing
        frames_per_transition: Nombre d'images pour chaque transition
        morph_type: Type de morphing à utiliser
        hold_duration: Nombre d'images à tenir chaque couche avant la transition
    
    Returns:
        Liste complète d'images avec toutes les transitions
    """
    if len(layers) < 2:
        return layers
    
    all_frames = []
    
    for i in range(len(layers) - 1):
        # Tenir la couche actuelle
        for _ in range(hold_duration):
            all_frames.append(layers[i].copy())
        
        # Morphing vers la couche suivante
        morph_frames = morph_between_layers(
            layers[i],
            layers[i + 1],
            num_frames=frames_per_transition,
            morph_type=morph_type
        )
        all_frames.extend(morph_frames)
    
    # Tenir la dernière couche
    for _ in range(hold_duration):
        all_frames.append(layers[-1].copy())
    
    return all_frames


def morph_with_content_alignment(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int = 30,
    align_method: str = 'center'
) -> List[np.ndarray]:
    """
    Morphing avec alignement intelligent du contenu.
    
    Args:
        layer1: Première couche
        layer2: Deuxième couche
        num_frames: Nombre d'images intermédiaires
        align_method: Méthode d'alignement ('center', 'mass_center', 'none')
    
    Returns:
        Liste d'images représentant la transition alignée
    """
    # Copier les couches pour ne pas modifier les originales
    l1 = layer1.copy()
    l2 = layer2.copy()
    
    # S'assurer que les deux couches ont la même taille
    if l1.shape != l2.shape:
        l2 = cv2.resize(l2, (l1.shape[1], l1.shape[0]))
    
    if align_method == 'center':
        # Les couches sont déjà centrées par défaut
        pass
    elif align_method == 'mass_center':
        # Aligner par centre de masse du contenu
        l1, l2 = _align_by_mass_center(l1, l2)
    
    # Effectuer le morphing sur les couches alignées
    return morph_between_layers(l1, l2, num_frames, morph_type='crossfade')


def _align_by_mass_center(
    layer1: np.ndarray,
    layer2: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Aligne deux couches par leur centre de masse de contenu.
    """
    def get_mass_center(img):
        """Calcule le centre de masse du contenu non blanc."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        content = gray < 250
        
        if not np.any(content):
            return img.shape[1] // 2, img.shape[0] // 2
        
        y_coords, x_coords = np.where(content)
        center_x = int(np.mean(x_coords))
        center_y = int(np.mean(y_coords))
        
        return center_x, center_y
    
    # Calculer les centres de masse
    cx1, cy1 = get_mass_center(layer1)
    cx2, cy2 = get_mass_center(layer2)
    
    # Calculer le décalage nécessaire
    offset_x = cx1 - cx2
    offset_y = cy1 - cy2
    
    # Translater layer2 pour aligner les centres de masse
    if offset_x != 0 or offset_y != 0:
        translation_matrix = np.float32([[1, 0, offset_x], [0, 1, offset_y]])
        layer2_aligned = cv2.warpAffine(
            layer2,
            translation_matrix,
            (layer2.shape[1], layer2.shape[0]),
            borderValue=(255, 255, 255)
        )
    else:
        layer2_aligned = layer2
    
    return layer1, layer2_aligned


def create_morph_with_path(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_frames: int = 30,
    path_points: Optional[List[Tuple[int, int]]] = None
) -> List[np.ndarray]:
    """
    Crée un morphing où layer1 se déplace le long d'un chemin tout en se transformant.
    
    Args:
        layer1: Première couche (mobile)
        layer2: Deuxième couche (destination)
        num_frames: Nombre d'images intermédiaires
        path_points: Points définissant le chemin de déplacement [(x, y), ...]
                    Si None, utilise une ligne droite
    
    Returns:
        Liste d'images avec morphing et déplacement
    """
    if path_points is None or len(path_points) < 2:
        # Pas de chemin spécifié, utiliser morphing simple
        return morph_between_layers(layer1, layer2, num_frames)
    
    frames = []
    canvas_shape = layer1.shape
    
    # Interpoler les points du chemin pour avoir num_frames positions
    path_positions = _interpolate_path(path_points, num_frames)
    
    for i, (x, y) in enumerate(path_positions):
        # Calculer le facteur de morphing
        alpha = i / (num_frames - 1) if num_frames > 1 else 1.0
        
        # Mélanger layer1 et layer2
        morphed = cv2.addWeighted(layer1, 1 - alpha, layer2, alpha, 0)
        
        # Créer un canvas blanc
        frame = np.ones(canvas_shape, dtype=np.uint8) * 255
        
        # Placer l'image morphée à la position du chemin
        h, w = morphed.shape[:2]
        start_x = max(0, x - w // 2)
        start_y = max(0, y - h // 2)
        end_x = min(canvas_shape[1], start_x + w)
        end_y = min(canvas_shape[0], start_y + h)
        
        src_x = 0 if start_x == x - w // 2 else -(x - w // 2)
        src_y = 0 if start_y == y - h // 2 else -(y - h // 2)
        src_end_x = src_x + (end_x - start_x)
        src_end_y = src_y + (end_y - start_y)
        
        frame[start_y:end_y, start_x:end_x] = morphed[src_y:src_end_y, src_x:src_end_x]
        frames.append(frame)
    
    return frames


def _interpolate_path(
    path_points: List[Tuple[int, int]],
    num_points: int
) -> List[Tuple[int, int]]:
    """
    Interpole un chemin pour obtenir un nombre spécifique de points.
    """
    if len(path_points) == 0:
        return []
    if len(path_points) == 1:
        return path_points * num_points
    
    # Calculer les distances cumulées le long du chemin
    distances = [0]
    for i in range(1, len(path_points)):
        dx = path_points[i][0] - path_points[i-1][0]
        dy = path_points[i][1] - path_points[i-1][1]
        dist = np.sqrt(dx*dx + dy*dy)
        distances.append(distances[-1] + dist)
    
    total_distance = distances[-1]
    if total_distance == 0:
        return path_points * num_points
    
    # Interpoler uniformément le long du chemin
    interpolated = []
    for i in range(num_points):
        target_dist = (i / (num_points - 1)) * total_distance if num_points > 1 else 0
        
        # Trouver le segment correspondant
        for j in range(len(distances) - 1):
            if distances[j] <= target_dist <= distances[j + 1]:
                # Interpoler entre path_points[j] et path_points[j+1]
                segment_dist = distances[j + 1] - distances[j]
                if segment_dist > 0:
                    t = (target_dist - distances[j]) / segment_dist
                else:
                    t = 0
                
                x = int(path_points[j][0] * (1 - t) + path_points[j + 1][0] * t)
                y = int(path_points[j][1] * (1 - t) + path_points[j + 1][1] * t)
                interpolated.append((x, y))
                break
    
    return interpolated


def get_morph_preview_grid(
    layer1: np.ndarray,
    layer2: np.ndarray,
    num_previews: int = 5
) -> np.ndarray:
    """
    Génère une grille d'aperçus montrant les étapes clés du morphing.
    
    Args:
        layer1: Première couche
        layer2: Deuxième couche
        num_previews: Nombre d'aperçus à générer (y compris début et fin)
    
    Returns:
        Image unique montrant tous les aperçus en grille
    """
    # Générer les frames de morphing
    morph_frames = morph_between_layers(layer1, layer2, num_previews)
    
    # Calculer la taille de la grille
    cols = min(num_previews, 5)
    rows = (num_previews + cols - 1) // cols
    
    # Créer le canvas pour la grille
    h, w = layer1.shape[:2]
    grid = np.ones((h * rows, w * cols, 3), dtype=np.uint8) * 255
    
    # Placer chaque frame dans la grille
    for i, frame in enumerate(morph_frames):
        row = i // cols
        col = i % cols
        grid[row*h:(row+1)*h, col*w:(col+1)*w] = frame
    
    return grid
