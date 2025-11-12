"""
Image Processing Cache System

This module provides persistent caching for processed images and their extracted features.
Similar to the SVG points cache, this avoids expensive re-processing of images,
significantly improving performance.

Key features:
- SQLite-based persistent storage
- Cache key based on image content hash + processing parameters
- Stores processed image data and metadata
- Automatic cache invalidation when image file changes
- Thread-safe operations
"""

import os
import sqlite3
import json
import hashlib
import threading
import pickle
import base64
from typing import Optional, Dict, Any, Tuple
from pathlib import Path
import numpy as np


class ImageProcessingCache:
    """
    Persistent cache for processed images and their features.
    
    The cache stores:
    - Processed image arrays (resized, thresholded, etc.)
    - Image dimensions and properties
    - Processing parameters (resize dimensions, threshold values)
    - File hash for invalidation
    """
    
    def __init__(self, db_path: str = None):
        """
        Initialize the image processing cache.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location
                     in the project directory.
        """
        if db_path is None:
            # Default to a cache directory in the project
            cache_dir = os.path.join(os.path.dirname(__file__), '.cache')
            os.makedirs(cache_dir, exist_ok=True)
            db_path = os.path.join(cache_dir, 'image_cache.db')
        
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
        
        # Statistics
        self.hits = 0
        self.misses = 0
    
    def _init_database(self):
        """Initialize the database schema."""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create the cache table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS image_cache (
                    cache_key TEXT PRIMARY KEY,
                    image_path TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    resize_width INTEGER NOT NULL,
                    resize_height INTEGER NOT NULL,
                    original_width INTEGER NOT NULL,
                    original_height INTEGER NOT NULL,
                    processed_data BLOB NOT NULL,
                    processing_params TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create index for faster lookups
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_image_path 
                ON image_cache(image_path)
            ''')
            
            conn.commit()
            conn.close()
    
    def _compute_file_hash(self, file_path: str) -> str:
        """
        Compute SHA256 hash of file contents.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Hexadecimal hash string
        """
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            # Read in chunks to handle large files
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def _make_cache_key(self, image_path: str, resize_width: int, resize_height: int, 
                       processing_params: Dict[str, Any]) -> str:
        """
        Generate a unique cache key for an image with specific processing parameters.
        
        Args:
            image_path: Path to the image file
            resize_width: Target width for resizing
            resize_height: Target height for resizing
            processing_params: Additional processing parameters (e.g., threshold values)
            
        Returns:
            Cache key string
        """
        params_str = json.dumps(processing_params, sort_keys=True)
        key_data = f"{image_path}:{resize_width}x{resize_height}:{params_str}"
        return hashlib.sha256(key_data.encode()).hexdigest()
    
    def get(self, image_path: str, resize_width: int, resize_height: int,
            processing_params: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached processed image data.
        
        Args:
            image_path: Path to the image file
            resize_width: Target width for resizing
            resize_height: Target height for resizing
            processing_params: Additional processing parameters
            
        Returns:
            Dictionary with processed data or None if not cached or invalidated
        """
        if processing_params is None:
            processing_params = {}
        
        cache_key = self._make_cache_key(image_path, resize_width, resize_height, processing_params)
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT file_hash, processed_data, original_width, original_height
                FROM image_cache
                WHERE cache_key = ?
            ''', (cache_key,))
            
            row = cursor.fetchone()
            
            if row is None:
                conn.close()
                self.misses += 1
                return None
            
            cached_hash, processed_data_blob, orig_width, orig_height = row
            
            # Verify file hasn't changed
            try:
                current_hash = self._compute_file_hash(image_path)
                if current_hash != cached_hash:
                    # File changed, invalidate cache
                    cursor.execute('DELETE FROM image_cache WHERE cache_key = ?', (cache_key,))
                    conn.commit()
                    conn.close()
                    self.misses += 1
                    return None
            except (OSError, IOError):
                # File not accessible, can't verify
                conn.close()
                self.misses += 1
                return None
            
            # Update last accessed time
            cursor.execute('''
                UPDATE image_cache 
                SET last_accessed = CURRENT_TIMESTAMP 
                WHERE cache_key = ?
            ''', (cache_key,))
            
            conn.commit()
            conn.close()
            
            # Deserialize the processed data
            processed_data = pickle.loads(processed_data_blob)
            
            self.hits += 1
            return {
                'processed_data': processed_data,
                'original_width': orig_width,
                'original_height': orig_height,
                'resize_width': resize_width,
                'resize_height': resize_height
            }
    
    def put(self, image_path: str, resize_width: int, resize_height: int,
            original_width: int, original_height: int,
            processed_data: Any, processing_params: Dict[str, Any] = None):
        """
        Store processed image data in cache.
        
        Args:
            image_path: Path to the image file
            resize_width: Target width for resizing
            resize_height: Target height for resizing
            original_width: Original image width
            original_height: Original image height
            processed_data: Processed image data (numpy arrays, etc.)
            processing_params: Additional processing parameters
        """
        if processing_params is None:
            processing_params = {}
        
        cache_key = self._make_cache_key(image_path, resize_width, resize_height, processing_params)
        
        try:
            file_hash = self._compute_file_hash(image_path)
        except (OSError, IOError):
            # Can't hash file, don't cache
            return
        
        # Serialize the processed data
        processed_data_blob = pickle.dumps(processed_data)
        processing_params_json = json.dumps(processing_params)
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO image_cache
                (cache_key, image_path, file_hash, resize_width, resize_height,
                 original_width, original_height, processed_data, processing_params)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (cache_key, image_path, file_hash, resize_width, resize_height,
                  original_width, original_height, processed_data_blob, processing_params_json))
            
            conn.commit()
            conn.close()
    
    def clear(self):
        """Clear all cached data."""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM image_cache')
            conn.commit()
            conn.close()
        
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': self.hits / (self.hits + self.misses) if (self.hits + self.misses) > 0 else 0
        }


# Global cache instance
_image_cache = None


def get_image_cache() -> ImageProcessingCache:
    """Get or create the global image cache instance."""
    global _image_cache
    if _image_cache is None:
        _image_cache = ImageProcessingCache()
    return _image_cache


def reset_image_cache():
    """Reset the global image cache instance."""
    global _image_cache
    if _image_cache is not None:
        _image_cache.clear()
    _image_cache = None
