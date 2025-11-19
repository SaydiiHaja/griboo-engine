"""
Intelligent caching system for whiteboard animator.
Provides memoization and caching for repetitive operations.
"""

import numpy as np
import cv2
from functools import lru_cache
from typing import Optional, Tuple, Dict

class AnimationCache:
    """
    Smart cache for animation-related operations.
    Caches computationally expensive operations that are repeated.
    """
    
    def __init__(self):
        # Cache for 3-channel masks (expanded from grayscale)
        # Key is (id, shape) to handle different-sized crops correctly
        self.mask_3ch_cache: Dict[Tuple[int, Tuple[int, ...]], np.ndarray] = {}
        
        # Cache for hand/eraser crops at different positions
        self.crop_cache: Dict[Tuple, Dict] = {}
        
        # Cache for watermark image
        self.watermark_cache: Optional[np.ndarray] = None
        self.watermark_path_cached: Optional[str] = None
        
        # Cache for tile content masks
        self.tile_mask_cache: Dict[Tuple, np.ndarray] = {}
        
        # Statistics
        self.cache_hits = 0
        self.cache_misses = 0
    
    def get_mask_3ch(self, mask_2d: np.ndarray) -> np.ndarray:
        """
        Get 3-channel version of a 2D mask.
        Caches the result to avoid repeated np.stack operations.
        
        Args:
            mask_2d: 2D grayscale mask
            
        Returns:
            3-channel mask (repeated across channels)
        """
        # Use shape as part of cache key to avoid shape mismatches
        # id() alone is insufficient because numpy may reuse memory addresses
        cache_key = (id(mask_2d), mask_2d.shape)
        
        if cache_key in self.mask_3ch_cache:
            self.cache_hits += 1
            return self.mask_3ch_cache[cache_key]
        
        # Create 3-channel mask
        mask_3ch = np.stack([mask_2d] * 3, axis=2)
        
        # Cache it (but limit cache size to avoid memory issues)
        if len(self.mask_3ch_cache) < 100:
            self.mask_3ch_cache[cache_key] = mask_3ch
        
        self.cache_misses += 1
        return mask_3ch
    
    def _compute_crop_result(
        self,
        hand: np.ndarray,
        hand_mask_inv: np.ndarray,
        coord_x: int,
        coord_y: int,
        hand_ht: int,
        hand_wd: int,
        img_ht: int,
        img_wd: int
    ) -> Dict:
        """
        Helper method to compute crop information for a given position.
        Extracted to avoid code duplication between cache hit and miss paths.
        """
        # Calculate intersection with image bounds
        # Handle negative coordinates (off-screen left/top)
        x_start = max(0, coord_x)
        y_start = max(0, coord_y)
        
        # Handle off-screen right/bottom
        x_end = min(img_wd, coord_x + hand_wd)
        y_end = min(img_ht, coord_y + hand_ht)
        
        # Check if there is any overlap
        if x_end <= x_start or y_end <= y_start:
            # No overlap, return empty crops
            return {
                'hand_crop': np.zeros((0, 0, 3), dtype=hand.dtype),
                'mask_crop': np.zeros((0, 0), dtype=hand_mask_inv.dtype),
                'crop_ht': 0,
                'crop_wd': 0,
                'y_slice': slice(0, 0),
                'x_slice': slice(0, 0)
            }
            
        # Calculate crop coordinates within the hand image
        hand_x_start = x_start - coord_x
        hand_y_start = y_start - coord_y
        hand_x_end = hand_x_start + (x_end - x_start)
        hand_y_end = hand_y_start + (y_end - y_start)
        
        # Compute crops
        hand_crop = hand[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
        mask_crop = hand_mask_inv[hand_y_start:hand_y_end, hand_x_start:hand_x_end]
        
        return {
            'hand_crop': hand_crop,
            'mask_crop': mask_crop,
            'crop_ht': y_end - y_start,
            'crop_wd': x_end - x_start,
            'y_slice': slice(y_start, y_end),
            'x_slice': slice(x_start, x_end)
        }
    
    def get_hand_crop(
        self, 
        hand: np.ndarray,
        hand_mask_inv: np.ndarray,
        coord_x: int,
        coord_y: int,
        hand_ht: int,
        hand_wd: int,
        img_ht: int,
        img_wd: int
    ) -> Dict:
        """
        Get pre-computed crop information for hand at given position.
        Caches crop calculations to avoid repeated computation.
        
        Note: Cache uses exact coordinates (no rounding) to ensure dimensional correctness.
        While this may reduce cache hit rate slightly, it prevents shape mismatch bugs.
        
        Returns:
            Dict with 'hand_crop', 'mask_crop', 'crop_ht', 'crop_wd', 'y_slice', 'x_slice'
        """
        # Use exact coordinates for cache key (no rounding)
        # Rounding was causing shape mismatches when cached crops were reused
        cache_key = (coord_x, coord_y, hand_ht, hand_wd, img_ht, img_wd)
        
        if cache_key in self.crop_cache:
            self.cache_hits += 1
            return self.crop_cache[cache_key]
        
        # Compute crop result
        result = self._compute_crop_result(
            hand, hand_mask_inv, coord_x, coord_y,
            hand_ht, hand_wd, img_ht, img_wd
        )
        
        # Cache it (limit size)
        if len(self.crop_cache) < 500:
            self.crop_cache[cache_key] = result
        
        self.cache_misses += 1
        return result
    
    def get_watermark(self, watermark_path: str) -> Optional[np.ndarray]:
        """
        Get cached watermark image.
        Loads only once and caches for subsequent calls.
        
        Args:
            watermark_path: Path to watermark image
            
        Returns:
            Watermark image or None if loading failed
        """
        if watermark_path == self.watermark_path_cached and self.watermark_cache is not None:
            self.cache_hits += 1
            return self.watermark_cache
        
        # Load watermark
        try:
            watermark = cv2.imread(watermark_path, cv2.IMREAD_UNCHANGED)
            if watermark is not None:
                self.watermark_cache = watermark
                self.watermark_path_cached = watermark_path
                self.cache_misses += 1
                return watermark
        except Exception:
            pass
        
        return None
    
    def get_tile_mask(
        self,
        tile: np.ndarray,
        threshold: int,
        tile_pos: Tuple[int, int]
    ) -> np.ndarray:
        """
        Get content mask for a tile.
        Caches masks for tiles that haven't changed.
        
        Args:
            tile: Tile image data
            threshold: Threshold for content detection
            tile_pos: Position of tile in grid (i, j)
            
        Returns:
            Boolean mask of content pixels
        """
        cache_key = (*tile_pos, threshold, tile.shape[0], tile.shape[1])
        
        if cache_key in self.tile_mask_cache:
            self.cache_hits += 1
            return self.tile_mask_cache[cache_key]
        
        # Compute mask
        mask = tile < threshold
        
        # Cache it (limit size)
        if len(self.tile_mask_cache) < 1000:
            self.tile_mask_cache[cache_key] = mask
        
        self.cache_misses += 1
        return mask
    
    def clear(self):
        """Clear all caches."""
        self.mask_3ch_cache.clear()
        self.crop_cache.clear()
        self.watermark_cache = None
        self.watermark_path_cached = None
        self.tile_mask_cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0
    
    def get_stats(self) -> Dict:
        """Get cache statistics."""
        total = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total * 100) if total > 0 else 0
        
        return {
            'hits': self.cache_hits,
            'misses': self.cache_misses,
            'total': total,
            'hit_rate': hit_rate,
            'mask_3ch_cached': len(self.mask_3ch_cache),
            'crops_cached': len(self.crop_cache),
            'tiles_cached': len(self.tile_mask_cache),
            'watermark_cached': self.watermark_cache is not None
        }
    
    def print_stats(self):
        """Print cache statistics."""
        stats = self.get_stats()
        print(f"\n📊 Cache Statistics:")
        print(f"   Hits: {stats['hits']}")
        print(f"   Misses: {stats['misses']}")
        print(f"   Hit Rate: {stats['hit_rate']:.1f}%")
        print(f"   3-Channel Masks Cached: {stats['mask_3ch_cached']}")
        print(f"   Hand Crops Cached: {stats['crops_cached']}")
        print(f"   Tiles Cached: {stats['tiles_cached']}")
        print(f"   Watermark Cached: {stats['watermark_cached']}")


# Global cache instance
_global_cache = AnimationCache()

def get_cache() -> AnimationCache:
    """Get the global cache instance."""
    return _global_cache

def reset_cache():
    """Reset the global cache."""
    _global_cache.clear()
