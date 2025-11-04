"""
Unified Points Cache System

This module provides a unified persistent caching system for extracted path points
from SVG, images, and text. By storing extracted points in a database, we avoid 
expensive re-extraction and re-processing, significantly improving performance.

Key features:
- SQLite-based persistent storage
- Supports SVG, image, and text caching
- Cache key based on content hash + extraction parameters
- Stores original dimensions for accurate scaling
- Automatic cache invalidation when content changes
- Thread-safe operations
"""

import os
import sqlite3
import json
import hashlib
import threading
from typing import List, Dict, Optional, Tuple, Union
from pathlib import Path


class UnifiedPointsCache:
    """
    Unified persistent cache for path points from multiple sources.
    
    The cache stores:
    - Extracted points from SVG files, images, and text
    - Original dimensions (bounding box)
    - Extraction parameters (sampling_rate, reverse, etc.)
    - Content hash for invalidation
    - Source type (svg, image, text)
    """
    
    def __init__(self, db_path: str = None, allow_temp_files: bool = False):
        """
        Initialize the unified points cache.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location
                     in the project directory.
            allow_temp_files: If True, allows caching temporary files (for testing)
        """
        if db_path is None:
            # Default to a cache directory in the project
            cache_dir = os.path.join(os.path.dirname(__file__), '.cache')
            os.makedirs(cache_dir, exist_ok=True)
            db_path = os.path.join(cache_dir, 'unified_points_cache.db')
        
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
            
            # Create the unified cache table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS unified_points_cache (
                    cache_key TEXT PRIMARY KEY,
                    source_type TEXT NOT NULL,
                    source_path TEXT,
                    content_hash TEXT NOT NULL,
                    parameters TEXT NOT NULL,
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
            
            # Create indices for faster lookups
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_source_type 
                ON unified_points_cache(source_type)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_source_path 
                ON unified_points_cache(source_path)
            ''')
            
            conn.commit()
            conn.close()
    
    def _compute_content_hash(self, content: Union[str, bytes]) -> str:
        """
        Compute SHA256 hash of content.
        
        Args:
            content: File path (str) or content bytes
            
        Returns:
            Hexadecimal hash string
        """
        sha256_hash = hashlib.sha256()
        
        if isinstance(content, str):
            # It's a file path
            try:
                with open(content, "rb") as f:
                    # Read in chunks for memory efficiency
                    for byte_block in iter(lambda: f.read(4096), b""):
                        sha256_hash.update(byte_block)
            except Exception as e:
                print(f"⚠️ Warning: Could not hash file {content}: {e}")
                return ""
        else:
            # It's bytes content
            sha256_hash.update(content)
        
        return sha256_hash.hexdigest()
    
    def _compute_cache_key(self, source_type: str, content_hash: str, 
                          parameters: Dict) -> str:
        """
        Compute cache key from source parameters.
        
        Args:
            source_type: Type of source ('svg', 'image', 'text')
            content_hash: Hash of content
            parameters: Dictionary of extraction parameters
            
        Returns:
            Cache key string
        """
        # Create a canonical parameter string
        param_str = json.dumps(parameters, sort_keys=True)
        key_data = f"{source_type}:{content_hash}:{param_str}"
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
        
        xs = [p['x'] for p in points if 'x' in p]
        ys = [p['y'] for p in points if 'y' in p]
        
        if not xs or not ys:
            return (0, 0, 0, 0)
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        width = max_x - min_x
        height = max_y - min_y
        
        return (min_x, min_y, width, height)
    
    def get(self, source_type: str, content: Union[str, bytes], 
            parameters: Dict) -> Optional[Dict]:
        """
        Retrieve cached points for a source.
        
        Args:
            source_type: Type of source ('svg', 'image', 'text')
            content: File path (str) or content bytes
            parameters: Dictionary of extraction parameters
            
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
        # For file paths, only cache local files (not URLs or temporary files)
        if isinstance(content, str):
            if not os.path.exists(content):
                return None
            
            # Skip temporary files (unless explicitly allowed for testing)
            if not self.allow_temp_files:
                if '/tmp' in content or '\\temp\\' in content.lower():
                    return None
        
        # Compute content hash for cache invalidation
        content_hash = self._compute_content_hash(content)
        if not content_hash:
            return None
        
        cache_key = self._compute_cache_key(source_type, content_hash, parameters)
        
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Retrieve from cache
                cursor.execute('''
                    SELECT points, original_width, original_height, 
                           original_min_x, original_min_y, content_hash
                    FROM unified_points_cache
                    WHERE cache_key = ?
                ''', (cache_key,))
                
                row = cursor.fetchone()
                
                if row:
                    points_json, orig_width, orig_height, orig_min_x, orig_min_y, cached_hash = row
                    
                    # Verify content hasn't changed
                    if cached_hash != content_hash:
                        # Content changed, invalidate cache
                        cursor.execute('DELETE FROM unified_points_cache WHERE cache_key = ?', (cache_key,))
                        conn.commit()
                        conn.close()
                        self.misses += 1
                        return None
                    
                    # Update last accessed time
                    cursor.execute('''
                        UPDATE unified_points_cache 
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
    
    def put(self, source_type: str, content: Union[str, bytes], 
            parameters: Dict, points: List[Dict]) -> bool:
        """
        Store extracted points in cache.
        
        Args:
            source_type: Type of source ('svg', 'image', 'text')
            content: File path (str) or content bytes
            parameters: Dictionary of extraction parameters
            points: Extracted points list
            
        Returns:
            True if successfully cached, False otherwise
        """
        # For file paths, only cache local files
        source_path = None
        if isinstance(content, str):
            source_path = content
            if not os.path.exists(content):
                return False
            
            # Skip temporary files (unless explicitly allowed for testing)
            if not self.allow_temp_files:
                if '/tmp' in content or '\\temp\\' in content.lower():
                    return False
        
        if not points:
            return False
        
        # Compute content hash
        content_hash = self._compute_content_hash(content)
        if not content_hash:
            return False
        
        # Compute bounding box
        min_x, min_y, width, height = self._compute_bounding_box(points)
        
        cache_key = self._compute_cache_key(source_type, content_hash, parameters)
        
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Store in cache (replace if exists)
                cursor.execute('''
                    INSERT OR REPLACE INTO unified_points_cache 
                    (cache_key, source_type, source_path, content_hash, parameters,
                     points, original_width, original_height, original_min_x, 
                     original_min_y, num_points)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    cache_key,
                    source_type,
                    source_path,
                    content_hash,
                    json.dumps(parameters, sort_keys=True),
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
    
    def clear(self, source_type: str = None, source_path: str = None):
        """
        Clear cache entries.
        
        Args:
            source_type: If provided, only clear entries for this type.
            source_path: If provided, only clear entries for this file.
                        If both are None, clear entire cache.
        """
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                if source_path:
                    cursor.execute('DELETE FROM unified_points_cache WHERE source_path = ?', (source_path,))
                    print(f"✓ Cleared cache for: {source_path}")
                elif source_type:
                    cursor.execute('DELETE FROM unified_points_cache WHERE source_type = ?', (source_type,))
                    print(f"✓ Cleared cache for type: {source_type}")
                else:
                    cursor.execute('DELETE FROM unified_points_cache')
                    print("✓ Cleared entire unified points cache")
                
                conn.commit()
                conn.close()
                
            except Exception as e:
                print(f"⚠️ Cache clear error: {e}")
    
    def get_stats(self, source_type: str = None) -> Dict:
        """
        Get cache statistics.
        
        Args:
            source_type: If provided, only get stats for this type
        
        Returns:
            Dictionary with cache statistics
        """
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Build query based on filter
                where_clause = ""
                params = []
                if source_type:
                    where_clause = "WHERE source_type = ?"
                    params = [source_type]
                
                # Total entries
                cursor.execute(f'SELECT COUNT(*) FROM unified_points_cache {where_clause}', params)
                total_entries = cursor.fetchone()[0]
                
                # Total points cached
                cursor.execute(f'SELECT SUM(num_points) FROM unified_points_cache {where_clause}', params)
                total_points = cursor.fetchone()[0] or 0
                
                # Database size
                db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
                
                # Breakdown by type
                cursor.execute('''
                    SELECT source_type, COUNT(*), SUM(num_points) 
                    FROM unified_points_cache 
                    GROUP BY source_type
                ''')
                type_breakdown = {row[0]: {'count': row[1], 'points': row[2] or 0} 
                                 for row in cursor.fetchall()}
                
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
                    'hit_rate': hit_rate,
                    'type_breakdown': type_breakdown
                }
                
            except Exception as e:
                print(f"⚠️ Stats error: {e}")
                return {}
    
    def print_stats(self, source_type: str = None):
        """Print cache statistics in a readable format."""
        stats = self.get_stats(source_type)
        
        print("\n📊 Unified Points Cache Statistics:")
        if source_type:
            print(f"   Filter: {source_type}")
        print(f"   Total cached entries: {stats.get('total_entries', 0)}")
        print(f"   Total points cached: {stats.get('total_points', 0):,}")
        print(f"   Database size: {stats.get('db_size_kb', 0):.2f} KB")
        print(f"   Cache hits: {stats.get('cache_hits', 0)}")
        print(f"   Cache misses: {stats.get('cache_misses', 0)}")
        print(f"   Hit rate: {stats.get('hit_rate', 0):.1f}%")
        
        type_breakdown = stats.get('type_breakdown', {})
        if type_breakdown:
            print("\n   Breakdown by type:")
            for src_type, data in type_breakdown.items():
                print(f"     {src_type}: {data['count']} entries, {data['points']:,} points")
    
    def list_cached_entries(self, source_type: str = None):
        """Print list of all cached entries."""
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                where_clause = ""
                params = []
                if source_type:
                    where_clause = "WHERE source_type = ?"
                    params = [source_type]
                
                cursor.execute(f'''
                    SELECT source_type, source_path, num_points, parameters,
                           created_at, last_accessed
                    FROM unified_points_cache
                    {where_clause}
                    ORDER BY last_accessed DESC
                ''', params)
                
                rows = cursor.fetchall()
                conn.close()
                
                if not rows:
                    print(f"\n📝 No cached entries" + (f" for type: {source_type}" if source_type else ""))
                    return
                
                print(f"\n📝 Cached Entries ({len(rows)}):")
                for src_type, src_path, num_points, params_str, created, accessed in rows:
                    print(f"\n  • Type: {src_type}")
                    if src_path:
                        print(f"    Path: {src_path}")
                    print(f"    Points: {num_points}")
                    try:
                        params = json.loads(params_str)
                        print(f"    Parameters: {params}")
                    except:
                        pass
                    print(f"    Created: {created}, Last accessed: {accessed}")
                
            except Exception as e:
                print(f"⚠️ Error listing cache: {e}")


def scale_points(points: List[Dict], target_width: float, target_height: float,
                original_width: float, original_height: float,
                original_min_x: float, original_min_y: float) -> List[Dict]:
    """
    Scale cached points to target dimensions.
    
    This function takes points extracted at original dimensions and
    scales them to match the target width/height specified by the user.
    
    Args:
        points: List of point dictionaries with 'x' and 'y' keys
        target_width: Desired width
        target_height: Desired height
        original_width: Original width
        original_height: Original height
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
        if 'x' not in point or 'y' not in point:
            continue
            
        # Normalize to 0-based, then scale
        x_normalized = point['x'] - original_min_x
        y_normalized = point['y'] - original_min_y
        
        scaled_point = {
            'x': x_normalized * scale_x,
            'y': y_normalized * scale_y
        }
        
        # Preserve additional markers if present
        for key in point:
            if key not in ['x', 'y']:
                scaled_point[key] = point[key]
        
        scaled_points.append(scaled_point)
    
    return scaled_points


# Global cache instance
_global_unified_cache = None

def get_unified_cache() -> UnifiedPointsCache:
    """Get the global unified points cache instance."""
    global _global_unified_cache
    if _global_unified_cache is None:
        _global_unified_cache = UnifiedPointsCache()
    return _global_unified_cache


def reset_unified_cache():
    """Reset the global unified cache."""
    cache = get_unified_cache()
    cache.clear()


if __name__ == '__main__':
    # Simple CLI for cache management
    import sys
    
    if len(sys.argv) < 2:
        print("Unified Points Cache Manager")
        print("\nUsage:")
        print("  python unified_points_cache.py stats [type]        - Show cache statistics")
        print("  python unified_points_cache.py list [type]         - List all cached entries")
        print("  python unified_points_cache.py clear [type|path]   - Clear cache")
        print("\nTypes: svg, image, text")
        sys.exit(0)
    
    cache = get_unified_cache()
    command = sys.argv[1]
    
    if command == 'stats':
        source_type = sys.argv[2] if len(sys.argv) > 2 else None
        cache.print_stats(source_type)
    elif command == 'list':
        source_type = sys.argv[2] if len(sys.argv) > 2 else None
        cache.list_cached_entries(source_type)
    elif command == 'clear':
        if len(sys.argv) > 2:
            arg = sys.argv[2]
            # Check if it's a type or path
            if arg in ['svg', 'image', 'text']:
                cache.clear(source_type=arg)
            else:
                cache.clear(source_path=arg)
        else:
            cache.clear()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
