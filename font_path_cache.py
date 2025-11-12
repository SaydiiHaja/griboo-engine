"""
Font Path Cache System

This module provides persistent caching for font path resolution.
Resolving font paths via fontconfig (fc-match) is expensive, so caching
these lookups significantly improves performance when rendering text.

Key features:
- SQLite-based persistent storage
- Cache key based on font name + style
- Automatic cache invalidation with configurable TTL
- Thread-safe operations
"""

import os
import sqlite3
import threading
import time
from typing import Optional, Dict
from pathlib import Path


class FontPathCache:
    """
    Persistent cache for font path resolution.
    
    The cache stores:
    - Font name to file path mappings
    - Font style information (normal, bold, italic, etc.)
    - Last verification timestamp for TTL-based invalidation
    """
    
    def __init__(self, db_path: str = None, ttl_seconds: int = 3600):
        """
        Initialize the font path cache.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location
                     in the project directory.
            ttl_seconds: Time-to-live for cache entries in seconds (default: 1 hour)
        """
        if db_path is None:
            # Default to a cache directory in the project
            cache_dir = os.path.join(os.path.dirname(__file__), '.cache')
            os.makedirs(cache_dir, exist_ok=True)
            db_path = os.path.join(cache_dir, 'font_path_cache.db')
        
        self.db_path = db_path
        self.ttl_seconds = ttl_seconds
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
                CREATE TABLE IF NOT EXISTS font_path_cache (
                    font_name TEXT NOT NULL,
                    font_style TEXT NOT NULL,
                    font_path TEXT,
                    last_verified REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (font_name, font_style)
                )
            ''')
            
            # Create index for faster lookups
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_font_lookup 
                ON font_path_cache(font_name, font_style)
            ''')
            
            conn.commit()
            conn.close()
    
    def get(self, font_name: str, font_style: str = 'normal') -> Optional[str]:
        """
        Retrieve cached font path.
        
        Args:
            font_name: Name of the font
            font_style: Style of the font (normal, bold, italic, etc.)
            
        Returns:
            Font file path or None if not cached or expired
        """
        current_time = time.time()
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT font_path, last_verified
                FROM font_path_cache
                WHERE font_name = ? AND font_style = ?
            ''', (font_name, font_style))
            
            row = cursor.fetchone()
            
            if row is None:
                conn.close()
                self.misses += 1
                return None
            
            font_path, last_verified = row
            
            # Check if cache entry has expired
            if current_time - last_verified > self.ttl_seconds:
                # Expired, remove from cache
                cursor.execute('''
                    DELETE FROM font_path_cache 
                    WHERE font_name = ? AND font_style = ?
                ''', (font_name, font_style))
                conn.commit()
                conn.close()
                self.misses += 1
                return None
            
            # Verify font file still exists
            if font_path and not os.path.exists(font_path):
                # File no longer exists, remove from cache
                cursor.execute('''
                    DELETE FROM font_path_cache 
                    WHERE font_name = ? AND font_style = ?
                ''', (font_name, font_style))
                conn.commit()
                conn.close()
                self.misses += 1
                return None
            
            # Update last accessed time
            cursor.execute('''
                UPDATE font_path_cache 
                SET last_accessed = CURRENT_TIMESTAMP 
                WHERE font_name = ? AND font_style = ?
            ''', (font_name, font_style))
            
            conn.commit()
            conn.close()
            
            self.hits += 1
            return font_path
    
    def put(self, font_name: str, font_style: str, font_path: Optional[str]):
        """
        Store font path in cache.
        
        Args:
            font_name: Name of the font
            font_style: Style of the font (normal, bold, italic, etc.)
            font_path: Path to font file, or None if not found
        """
        current_time = time.time()
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO font_path_cache
                (font_name, font_style, font_path, last_verified)
                VALUES (?, ?, ?, ?)
            ''', (font_name, font_style, font_path, current_time))
            
            conn.commit()
            conn.close()
    
    def clear(self):
        """Clear all cached data."""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM font_path_cache')
            conn.commit()
            conn.close()
        
        self.hits = 0
        self.misses = 0
    
    def cleanup_expired(self):
        """Remove expired cache entries."""
        current_time = time.time()
        expiry_threshold = current_time - self.ttl_seconds
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM font_path_cache 
                WHERE last_verified < ?
            ''', (expiry_threshold,))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
        
        return deleted_count
    
    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': self.hits / (self.hits + self.misses) if (self.hits + self.misses) > 0 else 0
        }


# Global cache instance
_font_cache = None


def get_font_cache() -> FontPathCache:
    """Get or create the global font cache instance."""
    global _font_cache
    if _font_cache is None:
        _font_cache = FontPathCache()
    return _font_cache


def reset_font_cache():
    """Reset the global font cache instance."""
    global _font_cache
    if _font_cache is not None:
        _font_cache.clear()
    _font_cache = None
