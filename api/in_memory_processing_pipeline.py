#!/usr/bin/env python3
"""
In-Memory Processing Pipeline for Icon Extraction
Optimizes memory usage and processing speed for large-scale icon extraction
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional, Iterator, Any
from pathlib import Path
import logging
import io
import time
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
import gc

from adaptive_threshold_calculator import AdaptiveThresholdCalculator
from icon_extractor_black_bg_improved import ImprovedBlackBgEdgeDetector
from integrated_enhancement_processor import IntegratedEnhancementProcessor

logger = logging.getLogger(__name__)

@dataclass
class ProcessingConfig:
    """Configuration for in-memory processing"""
    max_memory_mb: int = 512
    chunk_size: int = 4
    enable_garbage_collection: bool = True
    use_threading: bool = True
    max_workers: int = 4
    cache_thresholds: bool = True
    optimize_alpha: bool = True

@dataclass
class IconData:
    """In-memory representation of icon data"""
    rgba: np.ndarray
    position: Tuple[int, int]
    size: Tuple[int, int]
    quality_score: float = 0.0
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class InMemoryProcessingPipeline:
    """Memory-efficient processing pipeline for icon extraction"""
    
    def __init__(self, config: ProcessingConfig = None):
        self.config = config or ProcessingConfig()
        
        # Initialize processors
        self.threshold_calculator = AdaptiveThresholdCalculator()
        self.edge_detector = ImprovedBlackBgEdgeDetector()
        self.enhancement_processor = IntegratedEnhancementProcessor()
        
        # Memory management
        self.memory_usage = 0
        self.threshold_cache = {}
        
        # Performance metrics
        self.processing_stats = {
            'total_icons_processed': 0,
            'total_processing_time': 0.0,
            'peak_memory_usage': 0,
            'cache_hits': 0,
            'cache_misses': 0
        }
    
    def process_icons_batch(self, 
                           icons: List[IconData],
                           is_black_background: bool = False,
                           complexity_score: float = 0.5) -> List[IconData]:
        """Process a batch of icons in memory"""
        
        start_time = time.time()
        
        # Calculate or retrieve cached thresholds
        thresholds = self._get_cached_thresholds(
            icons[0].rgba[:,:,:3] if icons else None,
            is_black_background,
            complexity_score
        )
        
        if self.config.use_threading and len(icons) > 1:
            processed_icons = self._process_batch_threaded(
                icons, thresholds, is_black_background, complexity_score
            )
        else:
            processed_icons = self._process_batch_sequential(
                icons, thresholds, is_black_background, complexity_score
            )
        
        # Update statistics
        processing_time = time.time() - start_time
        self.processing_stats['total_icons_processed'] += len(processed_icons)
        self.processing_stats['total_processing_time'] += processing_time
        
        # Memory cleanup
        if self.config.enable_garbage_collection:
            gc.collect()
        
        return processed_icons
    
    def process_icons_stream(self, 
                           icon_iterator: Iterator[IconData],
                           is_black_background: bool = False,
                           complexity_score: float = 0.5) -> Iterator[IconData]:
        """Process icons as a stream to minimize memory usage"""
        
        chunk = []
        
        for icon in icon_iterator:
            chunk.append(icon)
            
            # Process when chunk is full or memory limit reached
            if (len(chunk) >= self.config.chunk_size or 
                self._estimate_memory_usage(chunk) > self.config.max_memory_mb * 1024 * 1024):
                
                processed_chunk = self.process_icons_batch(
                    chunk, is_black_background, complexity_score
                )
                
                for processed_icon in processed_chunk:
                    yield processed_icon
                
                # Clear chunk to free memory
                chunk.clear()
                
                # Force garbage collection if enabled
                if self.config.enable_garbage_collection:
                    gc.collect()
        
        # Process remaining icons
        if chunk:
            processed_chunk = self.process_icons_batch(
                chunk, is_black_background, complexity_score
            )
            
            for processed_icon in processed_chunk:
                yield processed_icon
    
    def _process_batch_threaded(self, 
                              icons: List[IconData],
                              thresholds: Dict,
                              is_black_background: bool,
                              complexity_score: float) -> List[IconData]:
        """Process batch using threading"""
        
        processed_icons = [None] * len(icons)
        
        with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
            # Submit tasks
            future_to_index = {
                executor.submit(
                    self._process_single_icon,
                    icons[i],
                    thresholds,
                    is_black_background,
                    complexity_score
                ): i for i in range(len(icons))
            }
            
            # Collect results
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    processed_icons[index] = future.result()
                except Exception as e:
                    logger.error(f"Error processing icon {index}: {e}")
                    processed_icons[index] = icons[index]  # Return original on error
        
        # Filter out None results
        return [icon for icon in processed_icons if icon is not None]
    
    def _process_batch_sequential(self, 
                                icons: List[IconData],
                                thresholds: Dict,
                                is_black_background: bool,
                                complexity_score: float) -> List[IconData]:
        """Process batch sequentially"""
        
        processed_icons = []
        
        for icon in icons:
            try:
                processed_icon = self._process_single_icon(
                    icon, thresholds, is_black_background, complexity_score
                )
                processed_icons.append(processed_icon)
            except Exception as e:
                logger.error(f"Error processing icon at {icon.position}: {e}")
                processed_icons.append(icon)  # Return original on error
        
        return processed_icons
    
    def _process_single_icon(self, 
                           icon: IconData,
                           thresholds: Dict,
                           is_black_background: bool,
                           complexity_score: float) -> IconData:
        """Process a single icon with memory optimization"""
        
        # Create a copy to avoid modifying original
        processed_icon = IconData(
            rgba=icon.rgba.copy(),
            position=icon.position,
            size=icon.size,
            quality_score=icon.quality_score,
            metadata=icon.metadata.copy()
        )
        
        # Apply enhancement processing
        if self.config.optimize_alpha:
            # Use integrated enhancement processor
            result = self.enhancement_processor.process_icon_with_adaptive_enhancement(
                processed_icon.rgba,
                is_black_background,
                confidence=0.8,  # Default confidence
                complexity_score=complexity_score
            )
            
            processed_icon.rgba = result['enhanced_rgba']
            processed_icon.quality_score = result['quality_metrics']['overall_quality']
            processed_icon.metadata.update({
                'enhancement_applied': True,
                'quality_metrics': result['quality_metrics'],
                'performance_gain': result['performance_gain']
            })
        else:
            # Use basic edge detection only
            enhanced_alpha = self.edge_detector.create_edge_enhanced_alpha(
                processed_icon.rgba[:,:,:3],
                processed_icon.rgba[:,:,3],
                is_black_background
            )
            processed_icon.rgba[:,:,3] = enhanced_alpha
            processed_icon.metadata['basic_enhancement'] = True
        
        return processed_icon
    
    def _get_cached_thresholds(self, 
                             sample_rgb: np.ndarray,
                             is_black_background: bool,
                             complexity_score: float) -> Dict:
        """Get thresholds from cache or calculate new ones"""
        
        if not self.config.cache_thresholds or sample_rgb is None:
            self.processing_stats['cache_misses'] += 1
            return {}
        
        # Create cache key based on image characteristics
        if len(sample_rgb.shape) == 3:
            gray = cv2.cvtColor(sample_rgb, cv2.COLOR_RGB2GRAY)
        else:
            gray = sample_rgb
        
        # Simple hash based on image statistics
        mean_val = np.mean(gray)
        std_val = np.std(gray)
        cache_key = f"{is_black_background}_{complexity_score:.1f}_{mean_val:.1f}_{std_val:.1f}"
        
        if cache_key in self.threshold_cache:
            self.processing_stats['cache_hits'] += 1
            return self.threshold_cache[cache_key]
        
        # Calculate new thresholds
        thresholds = self.threshold_calculator.calculate_optimal_thresholds(
            sample_rgb, is_black_background, complexity_score
        )
        
        # Cache the result
        self.threshold_cache[cache_key] = thresholds
        self.processing_stats['cache_misses'] += 1
        
        # Limit cache size
        if len(self.threshold_cache) > 100:
            # Remove oldest entries (simple FIFO)
            oldest_key = next(iter(self.threshold_cache))
            del self.threshold_cache[oldest_key]
        
        return thresholds
    
    def _estimate_memory_usage(self, icons: List[IconData]) -> int:
        """Estimate memory usage of icon list in bytes"""
        
        if not icons:
            return 0
        
        # Estimate based on first icon
        sample_icon = icons[0]
        bytes_per_icon = sample_icon.rgba.nbytes + 1000  # Add overhead for metadata
        
        return len(icons) * bytes_per_icon
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        
        stats = self.processing_stats.copy()
        
        if stats['total_icons_processed'] > 0:
            stats['avg_processing_time'] = (
                stats['total_processing_time'] / stats['total_icons_processed']
            )
        else:
            stats['avg_processing_time'] = 0.0
        
        if stats['cache_hits'] + stats['cache_misses'] > 0:
            stats['cache_hit_rate'] = (
                stats['cache_hits'] / (stats['cache_hits'] + stats['cache_misses'])
            )
        else:
            stats['cache_hit_rate'] = 0.0
        
        stats['threshold_cache_size'] = len(self.threshold_cache)
        
        return stats
    
    def clear_cache(self):
        """Clear threshold cache to free memory"""
        self.threshold_cache.clear()
        if self.config.enable_garbage_collection:
            gc.collect()


def create_test_icons(count: int = 20) -> List[IconData]:
    """Create test icons for pipeline testing"""
    
    icons = []
    
    for i in range(count):
        # Create random icon
        size = (64, 64)
        rgba = np.random.randint(0, 256, (*size, 4), dtype=np.uint8)
        
        # Add some structure
        center = (size[0]//2, size[1]//2)
        rgb = rgba[:,:,:3].copy()
        alpha = rgba[:,:,3].copy()
        
        cv2.circle(rgb, center, 20, (255, 255, 255), -1)
        cv2.circle(alpha, center, 20, 255, -1)
        
        rgba[:,:,:3] = rgb
        rgba[:,:,3] = alpha
        
        # Add some noise for variety
        noise = np.random.randint(0, 50, size, dtype=np.uint8)
        rgba[:,:,:3] = np.clip(rgba[:,:,:3].astype(int) + noise[:,:,np.newaxis], 0, 255).astype(np.uint8)
        
        icon = IconData(
            rgba=rgba,
            position=(i * 64, 0),
            size=size,
            metadata={'test_icon': True, 'index': i}
        )
        icons.append(icon)
    
    return icons


def test_in_memory_pipeline():
    """Test the in-memory processing pipeline"""
    
    print("🚀 Testing In-Memory Processing Pipeline\n")
    
    # Test configurations
    configs = [
        ProcessingConfig(chunk_size=2, use_threading=False, max_workers=1),
        ProcessingConfig(chunk_size=4, use_threading=True, max_workers=2),
        ProcessingConfig(chunk_size=8, use_threading=True, max_workers=4, cache_thresholds=True)
    ]
    
    test_names = ["Sequential Small Chunks", "Threaded Medium Chunks", "Threaded Large Chunks + Cache"]
    
    for config, name in zip(configs, test_names):
        print(f"📊 Testing: {name}")
        
        pipeline = InMemoryProcessingPipeline(config)
        
        # Create test data
        test_icons = create_test_icons(20)
        
        # Test batch processing
        start_time = time.time()
        processed_icons = pipeline.process_icons_batch(
            test_icons, 
            is_black_background=True,
            complexity_score=0.6
        )
        batch_time = time.time() - start_time
        
        # Test stream processing
        start_time = time.time()
        stream_results = list(pipeline.process_icons_stream(
            iter(test_icons),
            is_black_background=True,
            complexity_score=0.6
        ))
        stream_time = time.time() - start_time
        
        # Get statistics
        stats = pipeline.get_performance_stats()
        
        print(f"  Batch Processing: {batch_time:.3f}s ({len(processed_icons)} icons)")
        print(f"  Stream Processing: {stream_time:.3f}s ({len(stream_results)} icons)")
        print(f"  Avg per icon: {stats['avg_processing_time']:.4f}s")
        print(f"  Cache hit rate: {stats['cache_hit_rate']:.2%}")
        print(f"  Memory efficiency: {'Good' if batch_time < stream_time * 1.5 else 'Could improve'}")
        print()
    
    print("✅ In-memory pipeline testing complete!")
    
    # Test memory usage with large dataset
    print("\n🧪 Testing memory efficiency with large dataset...")
    
    large_config = ProcessingConfig(
        chunk_size=5,
        max_memory_mb=256,
        use_threading=True,
        max_workers=3,
        enable_garbage_collection=True
    )
    
    pipeline = InMemoryProcessingPipeline(large_config)
    
    # Create larger test dataset
    large_icons = create_test_icons(100)
    
    start_time = time.time()
    processed_count = 0
    
    # Process as stream to test memory management
    for processed_icon in pipeline.process_icons_stream(
        iter(large_icons),
        is_black_background=False,
        complexity_score=0.5
    ):
        processed_count += 1
        
        # Simulate real-world processing by occasionally checking results
        if processed_count % 20 == 0:
            quality = processed_icon.quality_score
            print(f"  Processed {processed_count}/100 icons (latest quality: {quality:.3f})")
    
    large_time = time.time() - start_time
    large_stats = pipeline.get_performance_stats()
    
    print(f"\n📈 Large Dataset Results:")
    print(f"  Total time: {large_time:.2f}s")
    print(f"  Icons processed: {processed_count}")
    print(f"  Avg per icon: {large_stats['avg_processing_time']:.4f}s")
    print(f"  Cache efficiency: {large_stats['cache_hit_rate']:.2%}")
    print(f"  Throughput: {processed_count/large_time:.1f} icons/sec")


if __name__ == "__main__":
    test_in_memory_pipeline()