#!/usr/bin/env python3
"""
Test script to verify parallel icon extractor integration with worker
"""
import os
import sys
import json
import time
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from parallel_icon_extractor import ParallelIconExtractor

def test_metadata_format():
    """Test that the parallel extractor generates correct metadata format"""
    print("Testing parallel extractor metadata format...")
    
    # Find a test image
    test_images = [
        "animal_moods.jpeg",
        "../animal_moods.jpeg",
        "test-image.png",
        "../test-image.png", 
        "../portrait.jpeg",
        "test_portrait.jpg"
    ]
    
    test_image = None
    for img in test_images:
        if os.path.exists(img):
            test_image = img
            break
    
    if not test_image:
        print("❌ No test image found. Please provide a test image.")
        return False
    
    print(f"✅ Using test image: {test_image}")
    
    # Create extractor
    extractor = ParallelIconExtractor(grid_size=(2, 2))
    
    # Extract icons
    output_dir = "test_parallel_output"
    start_time = time.time()
    
    try:
        results = extractor.extract_icons(test_image, output_dir)
        extraction_time = time.time() - start_time
        
        print(f"✅ Extraction completed in {extraction_time:.2f}s")
        print(f"   Icons extracted: {results.get('extracted_icons', 0)}")
        print(f"   Parallel workers: {results.get('parallel_workers', 'N/A')}")
        
        # Check metadata file
        metadata_path = Path(output_dir) / "ai_extraction_metadata.json"
        if not metadata_path.exists():
            print("❌ Metadata file not found at expected location")
            return False
        
        print("✅ Metadata file found: ai_extraction_metadata.json")
        
        # Load and verify metadata
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        # Check required fields
        required_fields = ['source', 'extraction_info', 'icons', 'ai_background_analysis']
        missing_fields = [field for field in required_fields if field not in metadata]
        
        if missing_fields:
            print(f"❌ Missing required fields: {missing_fields}")
            return False
        
        print("✅ All required metadata fields present")
        
        # Check extraction_info structure
        extraction_info = metadata.get('extraction_info', {})
        if 'grid' not in extraction_info or 'total_icons' not in extraction_info:
            print("❌ extraction_info missing required subfields")
            return False
        
        print("✅ extraction_info structure correct")
        
        # Check icons format
        icons = metadata.get('icons', [])
        if icons:
            icon = icons[0]
            required_icon_fields = ['name', 'position', 'file']
            missing_icon_fields = [field for field in required_icon_fields if field not in icon]
            
            if missing_icon_fields:
                print(f"❌ Icon missing required fields: {missing_icon_fields}")
                return False
            
            # Check icon naming convention
            if not icon['name'].startswith('ai_icon_'):
                print(f"❌ Icon name doesn't follow convention: {icon['name']}")
                return False
            
            print("✅ Icon format and naming correct")
        
        # Check showcase file
        showcase_path = Path(output_dir) / "ai_showcase.png"
        if not showcase_path.exists():
            print("❌ Showcase file not found at expected location")
            return False
        
        print("✅ Showcase file found: ai_showcase.png")
        
        # Check icon files
        icons_dir = Path(output_dir) / "icons"
        if icons_dir.exists():
            icon_files = list(icons_dir.glob("ai_icon_*.png"))
            print(f"✅ Found {len(icon_files)} icon files with correct naming")
        
        print("\n✅ All tests passed! Parallel extractor is compatible with worker.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Cleanup
        if os.path.exists(output_dir):
            import shutil
            shutil.rmtree(output_dir)
            print("🧹 Cleaned up test output directory")

def test_performance_comparison():
    """Compare performance with sequential extraction"""
    print("\n\nPerformance Comparison Test")
    print("=" * 50)
    
    # Find test image
    test_image = None
    for img in ["animal_moods.jpeg", "../animal_moods.jpeg", "test-image.png", "../test-image.png", "../portrait.jpeg"]:
        if os.path.exists(img):
            test_image = img
            break
    
    if not test_image:
        print("❌ No test image found for performance test")
        return
    
    print(f"Using test image: {test_image}")
    
    # Test with different grid sizes
    grid_sizes = [(2, 2), (3, 3), (4, 4), (5, 5)]
    
    for grid_size in grid_sizes:
        print(f"\nTesting {grid_size[0]}x{grid_size[1]} grid ({grid_size[0] * grid_size[1]} icons)")
        
        extractor = ParallelIconExtractor(grid_size=grid_size)
        output_dir = f"test_perf_{grid_size[0]}x{grid_size[1]}"
        
        start_time = time.time()
        try:
            results = extractor.extract_icons(test_image, output_dir)
            extraction_time = time.time() - start_time
            
            icons_extracted = results.get('extraction_info', {}).get('total_icons', 0)
            time_per_icon = extraction_time / max(icons_extracted, 1)
            
            print(f"  ✅ Extracted {icons_extracted} icons in {extraction_time:.2f}s")
            print(f"     Average: {time_per_icon:.3f}s per icon")
            print(f"     Workers: {results.get('quality_metrics', {}).get('parallel_workers', 'N/A')}")
            
            # Estimate speedup (assuming ~0.3s per icon sequential)
            estimated_sequential_time = icons_extracted * 0.3
            speedup = estimated_sequential_time / extraction_time
            print(f"     Estimated speedup: {speedup:.1f}x")
            
        except Exception as e:
            print(f"  ❌ Failed: {e}")
        finally:
            if os.path.exists(output_dir):
                import shutil
                shutil.rmtree(output_dir)

if __name__ == "__main__":
    print("Parallel Icon Extractor Integration Test")
    print("=" * 50)
    
    # Run tests
    if test_metadata_format():
        test_performance_comparison()
    else:
        print("\n❌ Basic integration test failed. Skipping performance test.")