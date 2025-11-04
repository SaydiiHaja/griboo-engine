"""
SVG Points Cache System

This module provides persistent caching for extracted SVG path points.
By storing extracted points in a database, we avoid expensive re-parsing
of SVG files, significantly improving performance.

Key features:
- SQLite-based persistent storage
- Cache key based on SVG content hash + extraction parameters
- Stores original dimensions for accurate scaling
- Automatic cache invalidation when SVG file changes
- Thread-safe operations
"""

import os
import sqlite3
import json
import hashlib
import threading
from typing import List, Dict, Optional, Tuple
from pathlib import Path


class SVGPointsCache:
    """
    Persistent cache for SVG path points.
    
    The cache stores:
    - Extracted points from SVG files
    - Original SVG dimensions (bounding box)
    - Extraction parameters (sampling_rate, reverse)
    - File hash for invalidation
    """
    
    def __init__(self, db_path: str = None, allow_temp_files: bool = False):
        """
        Initialize the SVG points cache.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location
                     in the project directory.
            allow_temp_files: If True, allows caching temporary files (for testing)
        """
        if db_path is None:
            # Default to a cache directory in the project
            cache_dir = os.path.join(os.path.dirname(__file__), '.cache')
            os.makedirs(cache_dir, exist_ok=True)
            db_path = os.path.join(cache_dir, 'svg_points_cache.db')
        
        self.db_path = db_path
        self.lock = threading.Lock()
        self.allow_temp_files = allow_temp_files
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
                CREATE TABLE IF NOT EXISTS svg_points_cache (
                    cache_key TEXT PRIMARY KEY,
                    svg_path TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    sampling_rate INTEGER NOT NULL,
                    reverse INTEGER NOT NULL,
                    points TEXT NOT NULL,
                    original_width REAL NOT NULL,
                    original_height REAL NOT NULL,
                    original_min_x REAL NOT NULL,
                    original_min_y REAL NOT NULL,
                    num_points INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create index for faster lookups
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_svg_path 
                ON svg_points_cache(svg_path)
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
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                # Read in chunks for memory efficiency
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            print(f"⚠️ Warning: Could not hash file {file_path}: {e}")
            return ""
    
    def _compute_cache_key(self, svg_path: str, file_hash: str, 
                          sampling_rate: int, reverse: bool) -> str:
        """
        Compute cache key from SVG parameters.
        
        Args:
            svg_path: Path to SVG file
            file_hash: Hash of file contents
            sampling_rate: Sampling rate used for extraction
            reverse: Whether points are reversed
            
        Returns:
            Cache key string
        """
        # Include file hash to invalidate cache when file changes
        key_data = f"{svg_path}:{file_hash}:{sampling_rate}:{reverse}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _compute_bounding_box(self, points: List[Dict]) -> Tuple[float, float, float, float]:
        """
        Compute bounding box of points.
        
        Args:
            points: List of point dictionaries with 'x' and 'y' keys
            
        Returns:
            Tuple of (min_x, min_y, width, height)
        """
        if not points:
            return (0, 0, 0, 0)
        
        xs = [p['x'] for p in points]
        ys = [p['y'] for p in points]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        width = max_x - min_x
        height = max_y - min_y
        
        return (min_x, min_y, width, height)
    
    def get(self, svg_path: str, sampling_rate: int, reverse: bool = False) -> Optional[Dict]:
        """
        Retrieve cached points for an SVG file.
        
        Args:
            svg_path: Path to the SVG file
            sampling_rate: Sampling rate to use
            reverse: Whether points should be reversed
            
        Returns:
            Dictionary with cached data or None if not found:
            {
                'points': List of points,
                'original_width': Original width,
                'original_height': Original height,
                'original_min_x': Original min x,
                'original_min_y': Original min y
            }
        """
        # Only cache local files (not URLs or temporary files)
        if not svg_path or not os.path.exists(svg_path):
            return None
        
        # Skip temporary files (unless explicitly allowed for testing)
        if not self.allow_temp_files:
            if '/tmp' in svg_path or '\\temp\\' in svg_path.lower():
                return None
        
        # Compute file hash for cache invalidation
        file_hash = self._compute_file_hash(svg_path)
        if not file_hash:
            return None
        
        cache_key = self._compute_cache_key(svg_path, file_hash, sampling_rate, reverse)
        
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Retrieve from cache
                cursor.execute('''
                    SELECT points, original_width, original_height, 
                           original_min_x, original_min_y, file_hash
                    FROM svg_points_cache
                    WHERE cache_key = ?
                ''', (cache_key,))
                
                row = cursor.fetchone()
                
                if row:
                    points_json, orig_width, orig_height, orig_min_x, orig_min_y, cached_hash = row
                    
                    # Verify file hasn't changed
                    if cached_hash != file_hash:
                        # File changed, invalidate cache
                        cursor.execute('DELETE FROM svg_points_cache WHERE cache_key = ?', (cache_key,))
                        conn.commit()
                        conn.close()
                        self.misses += 1
                        return None
                    
                    # Update last accessed time
                    cursor.execute('''
                        UPDATE svg_points_cache 
                        SET last_accessed = CURRENT_TIMESTAMP
                        WHERE cache_key = ?
                    ''', (cache_key,))
                    
                    conn.commit()
                    conn.close()
                    
                    self.hits += 1
                    
                    return {
                        'points': json.loads(points_json),
                        'original_width': orig_width,
                        'original_height': orig_height,
                        'original_min_x': orig_min_x,
                        'original_min_y': orig_min_y
                    }
                
                conn.close()
                self.misses += 1
                return None
                
            except Exception as e:
                print(f"⚠️ Cache retrieval error: {e}")
                self.misses += 1
                return None
    
    def put(self, svg_path: str, sampling_rate: int, reverse: bool, 
            points: List[Dict]) -> bool:
        """
        Store extracted points in cache.
        
        Args:
            svg_path: Path to the SVG file
            sampling_rate: Sampling rate used
            reverse: Whether points are reversed
            points: Extracted points list
            
        Returns:
            True if successfully cached, False otherwise
        """
        # Only cache local files
        if not svg_path or not os.path.exists(svg_path):
            return False
        
        # Skip temporary files (unless explicitly allowed for testing)
        if not self.allow_temp_files:
            if '/tmp' in svg_path or '\\temp\\' in svg_path.lower():
                return False
        
        if not points:
            return False
        
        # Compute file hash
        file_hash = self._compute_file_hash(svg_path)
        if not file_hash:
            return False
        
        # Compute bounding box
        min_x, min_y, width, height = self._compute_bounding_box(points)
        
        cache_key = self._compute_cache_key(svg_path, file_hash, sampling_rate, reverse)
        
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Store in cache (replace if exists)
                cursor.execute('''
                    INSERT OR REPLACE INTO svg_points_cache 
                    (cache_key, svg_path, file_hash, sampling_rate, reverse,
                     points, original_width, original_height, original_min_x, 
                     original_min_y, num_points)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    cache_key,
                    svg_path,
                    file_hash,
                    sampling_rate,
                    1 if reverse else 0,
                    json.dumps(points),
                    width,
                    height,
                    min_x,
                    min_y,
                    len(points)
                ))
                
                conn.commit()
                conn.close()
                return True
                
            except Exception as e:
                print(f"⚠️ Cache storage error: {e}")
                return False
    
    def clear(self, svg_path: str = None):
        """
        Clear cache entries.
        
        Args:
            svg_path: If provided, only clear entries for this file.
                     If None, clear entire cache.
        """
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                if svg_path:
                    cursor.execute('DELETE FROM svg_points_cache WHERE svg_path = ?', (svg_path,))
                    print(f"✓ Cleared cache for: {svg_path}")
                else:
                    cursor.execute('DELETE FROM svg_points_cache')
                    print("✓ Cleared entire SVG points cache")
                
                conn.commit()
                conn.close()
                
            except Exception as e:
                print(f"⚠️ Cache clear error: {e}")
    
    def get_stats(self) -> Dict:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Total entries
                cursor.execute('SELECT COUNT(*) FROM svg_points_cache')
                total_entries = cursor.fetchone()[0]
                
                # Total points cached
                cursor.execute('SELECT SUM(num_points) FROM svg_points_cache')
                total_points = cursor.fetchone()[0] or 0
                
                # Database size
                db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
                
                conn.close()
                
                # Hit rate
                total_requests = self.hits + self.misses
                hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
                
                return {
                    'total_entries': total_entries,
                    'total_points': total_points,
                    'db_size_kb': db_size / 1024,
                    'cache_hits': self.hits,
                    'cache_misses': self.misses,
                    'hit_rate': hit_rate
                }
                
            except Exception as e:
                print(f"⚠️ Stats error: {e}")
                return {}
    
    def print_stats(self):
        """Print cache statistics in a readable format."""
        stats = self.get_stats()
        
        print("\n📊 SVG Points Cache Statistics:")
        print(f"   Total cached SVG files: {stats.get('total_entries', 0)}")
        print(f"   Total points cached: {stats.get('total_points', 0):,}")
        print(f"   Database size: {stats.get('db_size_kb', 0):.2f} KB")
        print(f"   Cache hits: {stats.get('cache_hits', 0)}")
        print(f"   Cache misses: {stats.get('cache_misses', 0)}")
        print(f"   Hit rate: {stats.get('hit_rate', 0):.1f}%")
    
    def list_cached_files(self):
        """Print list of all cached SVG files."""
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT svg_path, num_points, sampling_rate, reverse,
                           created_at, last_accessed
                    FROM svg_points_cache
                    ORDER BY last_accessed DESC
                ''')
                
                rows = cursor.fetchall()
                conn.close()
                
                if not rows:
                    print("\n📝 No cached SVG files")
                    return
                
                print(f"\n📝 Cached SVG Files ({len(rows)}):")
                for svg_path, num_points, sampling_rate, reverse, created, accessed in rows:
                    print(f"\n  • {svg_path}")
                    print(f"    Points: {num_points}, Sampling: {sampling_rate}, Reversed: {bool(reverse)}")
                    print(f"    Created: {created}, Last accessed: {accessed}")
                
            except Exception as e:
                print(f"⚠️ Error listing cache: {e}")


def scale_points(points: List[Dict], target_width: float, target_height: float,
                original_width: float, original_height: float,
                original_min_x: float, original_min_y: float) -> List[Dict]:
    """
    Scale cached points to target dimensions.
    
    This function takes points extracted at original SVG dimensions and
    scales them to match the target width/height specified by the user.
    
    Args:
        points: List of point dictionaries with 'x' and 'y' keys
        target_width: Desired width
        target_height: Desired height
        original_width: Original SVG width
        original_height: Original SVG height
        original_min_x: Original minimum x coordinate
        original_min_y: Original minimum y coordinate
        
    Returns:
        List of scaled points
    """
    if not points or original_width <= 0 or original_height <= 0:
        return points
    
    # Calculate scale factors
    scale_x = target_width / original_width
    scale_y = target_height / original_height
    
    # Scale all points
    scaled_points = []
    for point in points:
        # Normalize to 0-based, then scale, then shift
        x_normalized = point['x'] - original_min_x
        y_normalized = point['y'] - original_min_y
        
        scaled_point = {
            'x': int(x_normalized * scale_x),
            'y': int(y_normalized * scale_y)
        }
        
        # Preserve pen_up marker if present
        if 'pen_up' in point:
            scaled_point['pen_up'] = point['pen_up']
        
        scaled_points.append(scaled_point)
    
    return scaled_points


# Global cache instance
_global_svg_cache = None

def get_svg_cache() -> SVGPointsCache:
    """Get the global SVG points cache instance."""
    global _global_svg_cache
    if _global_svg_cache is None:
        _global_svg_cache = SVGPointsCache()
    return _global_svg_cache


def reset_svg_cache():
    """Reset the global SVG cache."""
    cache = get_svg_cache()
    cache.clear()


if __name__ == '__main__':
    # Simple CLI for cache management
    import sys
    
    if len(sys.argv) < 2:
        print("SVG Points Cache Manager")
        print("\nUsage:")
        print("  python svg_points_cache.py stats    - Show cache statistics")
        print("  python svg_points_cache.py list     - List all cached files")
        print("  python svg_points_cache.py clear    - Clear entire cache")
        print("  python svg_points_cache.py clear <path> - Clear cache for specific file")
        sys.exit(0)
    
    cache = get_svg_cache()
    command = sys.argv[1]
    
    if command == 'stats':
        cache.print_stats()
    elif command == 'list':
        cache.list_cached_files()
    elif command == 'clear':
        if len(sys.argv) > 2:
            cache.clear(sys.argv[2])
        else:
            cache.clear()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
