"""
Multithreading engine for whiteboard animator.
Provides parallel processing for independent operations with automatic optimization.
"""

import threading
import queue
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from typing import List, Callable, Any, Optional, Dict
import numpy as np
import time

# Determine optimal number of workers
CPU_COUNT = multiprocessing.cpu_count()
DEFAULT_THREADS = max(2, CPU_COUNT - 1)  # Leave 1 CPU free for system

class ComplexityAnalyzer:
    """
    Analyzes task complexity to determine optimal thread count.
    """
    
    @staticmethod
    def estimate_complexity(task_type: str, item_count: int, data_size: int = 0) -> int:
        """
        Estimate computational complexity score.
        
        Args:
            task_type: Type of task ('tile', 'region', 'pixel', 'frame', 'effect')
            item_count: Number of items to process
            data_size: Size of data per item (pixels, bytes, etc.)
        
        Returns:
            Complexity score (higher = more complex)
        """
        # Base complexity by task type
        base_complexity = {
            'tile': 100,        # Tile-based drawing
            'region': 50,       # Region filling
            'pixel': 10,        # Pixel operations
            'frame': 200,       # Full frame processing
            'effect': 150,      # Effect application
            'mask': 80,         # Mask operations
            'conversion': 120   # Format conversions
        }
        
        base = base_complexity.get(task_type, 100)
        
        # Complexity scales with item count
        count_factor = min(item_count / 100, 10)  # Cap at 10x
        
        # Data size factor
        size_factor = min(data_size / 100000, 5) if data_size > 0 else 1
        
        complexity = base * count_factor * size_factor
        
        return int(complexity)
    
    @staticmethod
    def calculate_optimal_threads(complexity: int, max_workers: int = None) -> int:
        """
        Calculate optimal number of threads based on complexity.
        
        Args:
            complexity: Complexity score
            max_workers: Maximum threads available
        
        Returns:
            Optimal number of threads to use
        """
        if max_workers is None:
            max_workers = DEFAULT_THREADS
        
        # Thresholds for thread allocation
        if complexity < 500:
            # Low complexity: single thread is fine
            return 1
        elif complexity < 2000:
            # Medium complexity: use 2-4 threads
            return min(2, max_workers)
        elif complexity < 5000:
            # High complexity: use 4-6 threads
            return min(4, max_workers)
        else:
            # Very high complexity: use all available threads
            return max_workers
    
    @staticmethod
    def should_parallelize(item_count: int, complexity_per_item: int = 100) -> bool:
        """
        Determine if task should be parallelized.
        
        Args:
            item_count: Number of items
            complexity_per_item: Complexity per item
        
        Returns:
            True if parallelization is beneficial
        """
        # Don't parallelize if too few items (overhead not worth it)
        if item_count < 5:
            return False
        
        # Parallelize if total complexity is high enough
        total_complexity = item_count * complexity_per_item
        return total_complexity > 1000

class MultithreadEngine:
    """
    Intelligent multithreading engine for animation rendering.
    Parallelizes independent operations for maximum performance.
    Auto-adapts thread count based on task complexity.
    """
    
    def __init__(self, max_workers: Optional[int] = None, auto_adapt: bool = True):
        """
        Initialize the multithreading engine.
        
        Args:
            max_workers: Maximum number of worker threads (default: CPU_COUNT - 1)
            auto_adapt: Enable automatic thread count adaptation (default: True)
        """
        self.max_workers = max_workers or DEFAULT_THREADS
        self.auto_adapt = auto_adapt
        self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
        self.analyzer = ComplexityAnalyzer()
        self.stats = {
            'tasks_completed': 0,
            'tasks_failed': 0,
            'total_time_saved': 0.0,
            'adaptations': 0,
            'parallelizations': 0,
            'single_thread_ops': 0
        }
        mode = "adaptive" if auto_adapt else "fixed"
        print(f"🧵 Multithreading Engine initialized: {self.max_workers} workers ({mode} mode)")
    
    def auto_process(
        self,
        items: List[Any],
        process_func: Callable,
        task_type: str = 'tile',
        data_size: int = 0,
        *args,
        **kwargs
    ) -> List[Any]:
        """
        Automatically process items with optimal parallelization.
        Analyzes complexity and decides whether to parallelize.
        
        Args:
            items: List of items to process
            process_func: Function to process each item
            task_type: Type of task for complexity estimation
            data_size: Average data size per item
            *args, **kwargs: Additional arguments
            
        Returns:
            List of processed results
        """
        item_count = len(items)
        
        if not self.auto_adapt:
            # Fixed mode: always parallelize if items > 1
            if item_count > 1:
                return self._parallel_process(items, process_func, *args, **kwargs)
            else:
                return [process_func(items[0], *args, **kwargs)] if items else []
        
        # Calculate complexity
        complexity = self.analyzer.estimate_complexity(task_type, item_count, data_size)
        
        # Determine if parallelization is beneficial
        should_parallel = self.analyzer.should_parallelize(item_count, complexity // max(item_count, 1))
        
        if not should_parallel:
            # Sequential processing is more efficient
            self.stats['single_thread_ops'] += 1
            return [process_func(item, *args, **kwargs) for item in items]
        
        # Calculate optimal thread count
        optimal_threads = self.analyzer.calculate_optimal_threads(complexity, self.max_workers)
        
        # Adjust executor if needed
        if optimal_threads != self.max_workers:
            self.stats['adaptations'] += 1
            # Create a temporary executor with optimal thread count
            with ThreadPoolExecutor(max_workers=optimal_threads) as temp_executor:
                return self._parallel_process_with_executor(items, process_func, temp_executor, *args, **kwargs)
        
        self.stats['parallelizations'] += 1
        return self._parallel_process(items, process_func, *args, **kwargs)
    
    def _parallel_process(
        self,
        items: List[Any],
        process_func: Callable,
        *args,
        **kwargs
    ) -> List[Any]:
        """Internal method for parallel processing."""
        return self._parallel_process_with_executor(items, process_func, self.executor, *args, **kwargs)
    
    def _parallel_process_with_executor(
        self,
        items: List[Any],
        process_func: Callable,
        executor: ThreadPoolExecutor,
        *args,
        **kwargs
    ) -> List[Any]:
        """Process items with given executor."""
        futures = [executor.submit(process_func, item, *args, **kwargs) for item in items]
        
        results = []
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
                self.stats['tasks_completed'] += 1
            except Exception as e:
                print(f"⚠️ Task processing failed: {e}")
                self.stats['tasks_failed'] += 1
        
        return results
    
    def parallel_process_tiles(
        self, 
        tiles_data: List[Dict],
        process_func: Callable,
        *args,
        **kwargs
    ) -> List[Any]:
        """
        Process multiple tiles in parallel with auto-adaptation.
        
        Args:
            tiles_data: List of tile data dictionaries
            process_func: Function to process each tile
            *args, **kwargs: Additional arguments for process_func
            
        Returns:
            List of results from processing each tile
        """
        return self.auto_process(tiles_data, process_func, 'tile', 0, *args, **kwargs)
    
    def parallel_draw_frames(
        self,
        frame_data_list: List[Dict],
        draw_func: Callable
    ) -> List[np.ndarray]:
        """
        Draw multiple frames in parallel.
        
        Args:
            frame_data_list: List of frame data dictionaries
            draw_func: Function to draw each frame
            
        Returns:
            List of drawn frames
        """
        futures = []
        for frame_data in frame_data_list:
            future = self.executor.submit(draw_func, frame_data)
            futures.append(future)
        
        frames = []
        for future in as_completed(futures):
            try:
                frame = future.result()
                frames.append(frame)
                self.stats['tasks_completed'] += 1
            except Exception as e:
                print(f"⚠️ Frame drawing failed: {e}")
                self.stats['tasks_failed'] += 1
        
        return frames
    
    def parallel_apply_effects(
        self,
        frames: List[np.ndarray],
        effect_func: Callable,
        *args,
        **kwargs
    ) -> List[np.ndarray]:
        """
        Apply effects to multiple frames in parallel.
        
        Args:
            frames: List of frames to process
            effect_func: Function to apply effect
            *args, **kwargs: Additional arguments
            
        Returns:
            List of processed frames
        """
        def apply_to_frame(frame):
            return effect_func(frame, *args, **kwargs)
        
        futures = [self.executor.submit(apply_to_frame, frame) for frame in frames]
        
        processed_frames = []
        for future in as_completed(futures):
            try:
                processed_frame = future.result()
                processed_frames.append(processed_frame)
                self.stats['tasks_completed'] += 1
            except Exception as e:
                print(f"⚠️ Effect application failed: {e}")
                self.stats['tasks_failed'] += 1
        
        return processed_frames
    
    def parallel_batch_process(
        self,
        items: List[Any],
        batch_size: int,
        process_func: Callable
    ) -> List[Any]:
        """
        Process items in batches across multiple threads.
        
        Args:
            items: List of items to process
            batch_size: Number of items per batch
            process_func: Function to process each batch
            
        Returns:
            List of results
        """
        # Split into batches
        batches = [items[i:i + batch_size] for i in range(0, len(items), batch_size)]
        
        # Process batches in parallel
        futures = [self.executor.submit(process_func, batch) for batch in batches]
        
        all_results = []
        for future in as_completed(futures):
            try:
                batch_results = future.result()
                all_results.extend(batch_results)
                self.stats['tasks_completed'] += 1
            except Exception as e:
                print(f"⚠️ Batch processing failed: {e}")
                self.stats['tasks_failed'] += 1
        
        return all_results
    
    def parallel_region_fill(
        self,
        regions: List[Dict],
        fill_func: Callable,
        drawn_frame: np.ndarray,
        img: np.ndarray
    ) -> None:
        """
        Fill multiple regions in parallel (for flood_fill mode).
        Modifies drawn_frame in place using thread-safe operations.
        
        Args:
            regions: List of region dictionaries
            fill_func: Function to fill a region
            drawn_frame: Frame being drawn (modified in place)
            img: Source image
        """
        # Use a lock for thread-safe frame modification
        frame_lock = threading.Lock()
        
        def fill_region_safe(region):
            # Each thread fills its region independently
            region_pixels = region['pixels']
            y_coords, x_coords = region_pixels[0], region_pixels[1]
            
            # Create a copy of the region data to fill
            region_data = img[y_coords, x_coords].copy()
            
            # Thread-safe update of the shared frame
            with frame_lock:
                drawn_frame[y_coords, x_coords] = region_data
            
            return len(y_coords)
        
        futures = [self.executor.submit(fill_region_safe, region) for region in regions]
        
        for future in as_completed(futures):
            try:
                pixels_filled = future.result()
                self.stats['tasks_completed'] += 1
            except Exception as e:
                print(f"⚠️ Region fill failed: {e}")
                self.stats['tasks_failed'] += 1
    
    def shutdown(self):
        """Shutdown the thread pool."""
        self.executor.shutdown(wait=True)
    
    def get_stats(self) -> Dict:
        """Get multithreading statistics."""
        total_ops = self.stats['parallelizations'] + self.stats['single_thread_ops']
        parallel_rate = (self.stats['parallelizations'] / total_ops * 100) if total_ops > 0 else 0
        
        return {
            'max_workers': self.max_workers,
            'auto_adapt': self.auto_adapt,
            'tasks_completed': self.stats['tasks_completed'],
            'tasks_failed': self.stats['tasks_failed'],
            'adaptations': self.stats['adaptations'],
            'parallelizations': self.stats['parallelizations'],
            'single_thread_ops': self.stats['single_thread_ops'],
            'parallel_rate': parallel_rate,
            'success_rate': (
                self.stats['tasks_completed'] / 
                (self.stats['tasks_completed'] + self.stats['tasks_failed']) * 100
                if (self.stats['tasks_completed'] + self.stats['tasks_failed']) > 0
                else 0
            )
        }
    
    def print_stats(self):
        """Print multithreading statistics."""
        stats = self.get_stats()
        print(f"\n🧵 Multithreading Statistics:")
        print(f"   Mode: {'Adaptive' if stats['auto_adapt'] else 'Fixed'}")
        print(f"   Max Workers: {stats['max_workers']}")
        print(f"   Tasks Completed: {stats['tasks_completed']}")
        if stats['tasks_failed'] > 0:
            print(f"   Tasks Failed: {stats['tasks_failed']}")
        print(f"   Thread Adaptations: {stats['adaptations']}")
        print(f"   Parallel Operations: {stats['parallelizations']}")
        print(f"   Single-Thread Operations: {stats['single_thread_ops']}")
        print(f"   Parallelization Rate: {stats['parallel_rate']:.1f}%")
        print(f"   Success Rate: {stats['success_rate']:.1f}%")


# Global engine instance
_global_engine: Optional[MultithreadEngine] = None

def get_engine() -> MultithreadEngine:
    """Get or create the global multithreading engine."""
    global _global_engine
    if _global_engine is None:
        _global_engine = MultithreadEngine()
    return _global_engine

def shutdown_engine():
    """Shutdown the global engine."""
    global _global_engine
    if _global_engine is not None:
        _global_engine.shutdown()
        _global_engine = None

def batch_process_with_threads(
    items: List[Any],
    process_func: Callable,
    batch_size: int = 10,
    description: str = "Processing"
) -> List[Any]:
    """
    Convenience function for parallel batch processing.
    
    Args:
        items: Items to process
        process_func: Processing function
        batch_size: Batch size
        description: Description for logging
        
    Returns:
        List of results
    """
    engine = get_engine()
    print(f"🧵 {description} with {engine.max_workers} threads...")
    start_time = time.time()
    
    results = engine.parallel_batch_process(items, batch_size, process_func)
    
    elapsed = time.time() - start_time
    print(f"✅ {description} completed in {elapsed:.2f}s")
    
    return results
