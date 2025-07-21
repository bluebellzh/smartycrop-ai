#!/usr/bin/env python3
"""Test parallel extraction performance improvement"""

import sys
import time
from pathlib import Path

# Add API directory to path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from stable_icon_extractor import StableIconExtractor
from parallel_icon_extractor import ParallelIconExtractor

TEST_IMAGE = "/var/folders/53/5fc97xd14n3d9dslzxqv02zr0000gn/T/TemporaryItems/NSIRD_screencaptureui_d03O3E/Screenshot 2025-07-20 at 9.10.35 AM.png"

def test_extraction(extractor_class, name, output_dir):
    """Test icon extraction with given extractor"""
    print(f"\n{'='*60}")
    print(f"Testing {name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        extractor = extractor_class()
        results = extractor.extract_icons(TEST_IMAGE, output_dir)
        
        total_time = time.time() - start_time
        
        print(f"\n✅ Results:")
        
        # Handle different metadata formats
        if 'extracted_icons' in results:
            icons = results['extracted_icons']
            cells = results['total_cells']
        else:
            # Stable extractor format
            icons = results['extraction_info']['total_icons']
            cells = results['extraction_info']['grid']['rows'] * results['extraction_info']['grid']['cols']
        
        print(f"   Icons extracted: {icons}")
        print(f"   Total time: {total_time:.2f}s")
        print(f"   Time per icon: {total_time/cells:.2f}s")
        
        return {
            'name': name,
            'total_time': total_time,
            'icons': icons,
            'cells': cells
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Compare extraction performance"""
    print("🚀 Icon Extraction Performance Comparison")
    print("=========================================")
    
    # Test stable (sequential) extractor
    stable_result = test_extraction(
        StableIconExtractor, 
        "Stable Extractor (Sequential)",
        "test_stable_output"
    )
    
    # Test parallel extractor
    parallel_result = test_extraction(
        ParallelIconExtractor,
        "Parallel Extractor (Optimized)",
        "test_parallel_output"
    )
    
    # Compare results
    print(f"\n{'='*60}")
    print("📊 Performance Comparison")
    print(f"{'='*60}")
    
    if stable_result and parallel_result:
        speedup = stable_result['total_time'] / parallel_result['total_time']
        
        print(f"\nSequential: {stable_result['total_time']:.2f}s")
        print(f"Parallel:   {parallel_result['total_time']:.2f}s")
        print(f"\n🎯 Speedup: {speedup:.2f}x faster!")
        
        time_saved = stable_result['total_time'] - parallel_result['total_time']
        print(f"⏱️  Time saved: {time_saved:.2f}s ({time_saved/stable_result['total_time']*100:.1f}% reduction)")
        
        # Check output quality
        if stable_result['icons'] == parallel_result['icons']:
            print(f"\n✅ Output quality: Identical ({stable_result['icons']} icons)")
        else:
            print(f"\n⚠️  Output difference: Sequential={stable_result['icons']}, Parallel={parallel_result['icons']}")

if __name__ == "__main__":
    main()