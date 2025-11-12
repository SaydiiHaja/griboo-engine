#!/usr/bin/env python3
"""
Intelligent Eraser Module - Advanced erasing functionality for Griboo Engine

This module provides intelligent erasing features including:
- Content overlap detection
- Pre-erase suggestions
- Layer-specific erasing
- Erase mask functionality
"""

import numpy as np
import cv2
from typing import List, Tuple, Dict, Optional, Set


def detect_content_overlap(
    target_layer: np.ndarray,
    other_layers: List[np.ndarray],
    threshold: int = 250
) -> np.ndarray:
    """
    Détecte le contenu superposé entre une couche cible et d'autres couches.
    
    Args:
        target_layer: La couche où l'effacement est prévu (image numpy array)
        other_layers: Liste des autres couches à vérifier pour la superposition
        threshold: Seuil pour détecter le contenu (pixels < threshold sont considérés comme contenu)
    
    Returns:
        Masque booléen où True indique une zone de superposition
    """
    # Créer un masque pour le contenu de la couche cible (pixels non blancs)
    target_mask = np.any(target_layer < threshold, axis=2)
    
    # Créer un masque combiné pour toutes les autres couches
    other_content_mask = np.zeros(target_mask.shape, dtype=bool)
    
    for layer in other_layers:
        # Vérifier que la couche a la même taille
        if layer.shape[:2] != target_layer.shape[:2]:
            # Redimensionner si nécessaire
            layer = cv2.resize(layer, (target_layer.shape[1], target_layer.shape[0]))
        
        # Détecter le contenu dans cette couche
        layer_mask = np.any(layer < threshold, axis=2)
        other_content_mask = np.logical_or(other_content_mask, layer_mask)
    
    # La superposition est où le contenu cible ET le contenu d'autres couches existent
    overlap_mask = np.logical_and(target_mask, other_content_mask)
    
    return overlap_mask


def suggest_pre_erase(
    layer: np.ndarray,
    overlap_mask: Optional[np.ndarray] = None,
    min_region_size: int = 50
) -> Dict[str, any]:
    """
    Suggère des zones qui peuvent être effacées en toute sécurité.
    
    Args:
        layer: La couche à analyser
        overlap_mask: Masque de superposition optionnel (zones à éviter)
        min_region_size: Taille minimale d'une région pour être suggérée
    
    Returns:
        Dictionnaire avec les suggestions d'effacement
    """
    # Détecter le contenu (pixels non blancs)
    gray = cv2.cvtColor(layer, cv2.COLOR_BGR2GRAY)
    content_mask = gray < 250
    
    # Si un masque de superposition est fourni, exclure ces zones
    if overlap_mask is not None:
        safe_to_erase_mask = np.logical_and(content_mask, ~overlap_mask)
    else:
        safe_to_erase_mask = content_mask
    
    # Trouver les composants connectés (régions distinctes)
    safe_mask_uint8 = safe_to_erase_mask.astype(np.uint8) * 255
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
        safe_mask_uint8, connectivity=8
    )
    
    # Analyser chaque région
    suggestions = []
    total_erasable_pixels = 0
    
    for label_idx in range(1, num_labels):  # Skip background (0)
        region_size = stats[label_idx, cv2.CC_STAT_AREA]
        
        if region_size >= min_region_size:
            region_mask = (labels == label_idx)
            region_center = centroids[label_idx]
            
            suggestions.append({
                'region_id': label_idx,
                'size': int(region_size),
                'center': (int(region_center[0]), int(region_center[1])),
                'mask': region_mask,
                'bbox': (
                    int(stats[label_idx, cv2.CC_STAT_LEFT]),
                    int(stats[label_idx, cv2.CC_STAT_TOP]),
                    int(stats[label_idx, cv2.CC_STAT_WIDTH]),
                    int(stats[label_idx, cv2.CC_STAT_HEIGHT])
                )
            })
            total_erasable_pixels += region_size
    
    # Statistiques globales
    total_content = np.sum(content_mask)
    overlapped_content = np.sum(overlap_mask) if overlap_mask is not None else 0
    
    return {
        'suggestions': suggestions,
        'total_regions': len(suggestions),
        'total_erasable_pixels': int(total_erasable_pixels),
        'total_content_pixels': int(total_content),
        'overlapped_pixels': int(overlapped_content),
        'safe_erase_percentage': (total_erasable_pixels / total_content * 100) if total_content > 0 else 0
    }


def apply_layer_specific_erase(
    layers: List[Dict],
    target_layer_ids: List[str],
    erase_coords: List[Tuple[int, int]],
    erase_radius: int = 10
) -> List[Dict]:
    """
    Efface uniquement sur les couches spécifiées.
    
    Args:
        layers: Liste de dictionnaires de couches avec 'id' et 'image'
        target_layer_ids: Liste des IDs de couches à effacer
        erase_coords: Liste de coordonnées (x, y) où effacer
        erase_radius: Rayon de l'effacement en pixels
    
    Returns:
        Liste des couches mises à jour
    """
    updated_layers = []
    
    for layer in layers:
        layer_copy = layer.copy()
        
        # Vérifier si cette couche doit être effacée
        if layer.get('id') in target_layer_ids:
            # Obtenir l'image de la couche
            layer_img = layer.get('image')
            if layer_img is not None:
                # Créer une copie pour l'édition
                erased_img = layer_img.copy()
                
                # Effacer aux coordonnées spécifiées
                for x, y in erase_coords:
                    # Dessiner un cercle blanc (effacement)
                    cv2.circle(erased_img, (x, y), erase_radius, (255, 255, 255), -1)
                
                layer_copy['image'] = erased_img
        
        updated_layers.append(layer_copy)
    
    return updated_layers


def create_erase_mask(
    canvas_size: Tuple[int, int],
    protected_regions: List[Tuple[int, int, int, int]] = None,
    allow_regions: List[Tuple[int, int, int, int]] = None
) -> np.ndarray:
    """
    Crée un masque d'effacement non destructif.
    
    Args:
        canvas_size: (largeur, hauteur) du canvas
        protected_regions: Liste de régions (x, y, w, h) où l'effacement est interdit
        allow_regions: Liste de régions (x, y, w, h) où l'effacement est autorisé
                      Si None, tout est autorisé sauf les régions protégées
    
    Returns:
        Masque binaire (255 = peut effacer, 0 = protégé)
    """
    width, height = canvas_size
    
    # Commencer avec tout autorisé si allow_regions n'est pas spécifié
    if allow_regions is None:
        mask = np.ones((height, width), dtype=np.uint8) * 255
    else:
        # Commencer avec tout interdit
        mask = np.zeros((height, width), dtype=np.uint8)
        
        # Autoriser les régions spécifiées
        for x, y, w, h in allow_regions:
            mask[y:y+h, x:x+w] = 255
    
    # Protéger les régions spécifiées
    if protected_regions is not None:
        for x, y, w, h in protected_regions:
            mask[y:y+h, x:x+w] = 0
    
    return mask


def erase_with_mask(
    image: np.ndarray,
    erase_coords: List[Tuple[int, int]],
    erase_mask: np.ndarray,
    erase_radius: int = 10,
    erase_color: Tuple[int, int, int] = (255, 255, 255)
) -> np.ndarray:
    """
    Efface l'image en respectant un masque d'effacement.
    
    Args:
        image: Image à effacer
        erase_coords: Liste de coordonnées (x, y) où effacer
        erase_mask: Masque d'effacement (255 = peut effacer)
        erase_radius: Rayon de l'effacement
        erase_color: Couleur de l'effacement (blanc par défaut)
    
    Returns:
        Image effacée
    """
    result = image.copy()
    
    for x, y in erase_coords:
        # Créer une image temporaire pour le cercle d'effacement
        temp_mask = np.zeros(erase_mask.shape, dtype=np.uint8)
        cv2.circle(temp_mask, (x, y), erase_radius, 255, -1)
        
        # Combiner avec le masque d'effacement
        combined_mask = cv2.bitwise_and(temp_mask, erase_mask)
        
        # Appliquer l'effacement uniquement où le masque combiné le permet
        result[combined_mask > 0] = erase_color
    
    return result


def get_erase_preview(
    layer: np.ndarray,
    erase_coords: List[Tuple[int, int]],
    erase_radius: int = 10,
    preview_color: Tuple[int, int, int] = (255, 200, 200)
) -> np.ndarray:
    """
    Génère un aperçu de l'effacement avant application.
    
    Args:
        layer: La couche originale
        erase_coords: Coordonnées où l'effacement sera appliqué
        erase_radius: Rayon de l'effacement
        preview_color: Couleur pour visualiser l'effacement (rouge clair par défaut)
    
    Returns:
        Image avec aperçu de l'effacement
    """
    preview = layer.copy()
    
    for x, y in erase_coords:
        # Dessiner un cercle semi-transparent pour l'aperçu
        overlay = preview.copy()
        cv2.circle(overlay, (x, y), erase_radius, preview_color, -1)
        # Mélanger avec l'original pour l'effet de transparence
        cv2.addWeighted(overlay, 0.5, preview, 0.5, 0, preview)
    
    return preview


def analyze_erase_impact(
    layer: np.ndarray,
    erase_coords: List[Tuple[int, int]],
    erase_radius: int = 10,
    threshold: int = 250
) -> Dict[str, any]:
    """
    Analyse l'impact d'un effacement proposé.
    
    Args:
        layer: La couche à analyser
        erase_coords: Coordonnées proposées pour l'effacement
        erase_radius: Rayon de l'effacement
        threshold: Seuil pour détecter le contenu
    
    Returns:
        Dictionnaire avec les statistiques d'impact
    """
    # Détecter le contenu actuel
    gray = cv2.cvtColor(layer, cv2.COLOR_BGR2GRAY)
    content_mask = gray < threshold
    total_content = np.sum(content_mask)
    
    # Créer un masque pour les zones à effacer
    erase_mask = np.zeros(layer.shape[:2], dtype=np.uint8)
    for x, y in erase_coords:
        cv2.circle(erase_mask, (x, y), erase_radius, 255, -1)
    
    # Calculer combien de contenu sera affecté
    affected_content = np.sum(np.logical_and(content_mask, erase_mask > 0))
    
    # Calculer les statistiques
    content_loss_percentage = (affected_content / total_content * 100) if total_content > 0 else 0
    
    return {
        'total_content_pixels': int(total_content),
        'affected_pixels': int(affected_content),
        'content_loss_percentage': float(content_loss_percentage),
        'erase_points_count': len(erase_coords),
        'erase_area_per_point': int(np.pi * erase_radius ** 2)
    }
