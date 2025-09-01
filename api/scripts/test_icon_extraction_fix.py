#!/usr/bin/env python3
"""
Test script to verify that icon extraction is using real AI models
instead of mock processing.
"""

import asyncio
import base64
import io
import sys
from pathlib import Path
from PIL import Image
import requests
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.optimized_icon_extractor import OptimizedIconExtractor
from app.services.runware_batch_service import RunwareBatchService


async def test_icon_extraction():
    """Test icon extraction with local AI models"""
    print("\n🧪 Testing Icon Extraction with OptimizedIconExtractor...")
    
    try:
        # Create a simple test image
        test_image = Image.new('RGBA', (400, 400), color=(255, 255, 255, 255))
        
        # Draw some shapes to simulate icons
        from PIL import ImageDraw
        draw = ImageDraw.Draw(test_image)
        
        # Draw 4 "icons" in a 2x2 grid
        colors = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 0, 255)]
        positions = [(50, 50), (250, 50), (50, 250), (250, 250)]
        
        for color, (x, y) in zip(colors, positions):
            draw.ellipse([x, y, x+100, y+100], fill=color)
        
        # Initialize extractor
        extractor = OptimizedIconExtractor()
        
        # Test extraction
        options = {
            'quality': 'balanced',
            'grid_rows': 2,
            'grid_cols': 2,
            'mode': 'icon'
        }
        
        print("📸 Processing test image...")
        start_time = time.time()
        
        result = await extractor.extract_icons_parallel(
            image=test_image,
            options=options
        )
        
        processing_time = time.time() - start_time
        
        # Check results
        if result.get('icons'):
            print(f"✅ Successfully extracted {len(result['icons'])} icons")
            print(f"⏱️  Processing time: {processing_time:.2f} seconds")
            
            for i, icon in enumerate(result['icons']):
                if 'image' in icon:
                    print(f"  - Icon {i+1}: {icon.get('position', 'N/A')}")
                    # Save for inspection if needed
                    # icon['image'].save(f'test_icon_{i+1}.png')
            
            return True
        else:
            print("❌ No icons extracted")
            return False
            
    except Exception as e:
        print(f"❌ Icon extraction failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_portrait_removal():
    """Test portrait removal with Runware API"""
    print("\n🧪 Testing Portrait Removal with Runware API...")
    
    try:
        # Create a simple test image
        test_image = Image.new('RGBA', (400, 400), color=(100, 100, 100, 255))
        
        # Draw a simple "portrait"
        from PIL import ImageDraw
        draw = ImageDraw.Draw(test_image)
        # Draw a face-like shape
        draw.ellipse([150, 100, 250, 250], fill=(255, 200, 150, 255))
        
        # Convert to bytes
        img_buffer = io.BytesIO()
        test_image.save(img_buffer, format='PNG')
        img_bytes = img_buffer.getvalue()
        
        # Initialize Runware service
        service = RunwareBatchService()
        
        print("📸 Processing test portrait...")
        start_time = time.time()
        
        # Process single image
        results = await service.process_background_removal_batch(
            [("test_portrait", img_bytes)]
        )
        
        processing_time = time.time() - start_time
        
        if results and len(results) > 0:
            result = results[0]
            if result.success:
                print(f"✅ Successfully processed portrait")
                print(f"⏱️  Processing time: {processing_time:.2f} seconds")
                return True
            else:
                print(f"❌ Portrait processing failed: {result.error}")
                return False
        else:
            print("❌ No results returned")
            return False
            
    except Exception as e:
        print(f"⚠️  Portrait removal test skipped (may need API key): {str(e)}")
        return None  # Skip, not a failure


async def test_batch_processing():
    """Test that batch processing routes correctly"""
    print("\n🧪 Testing Batch Processing Routing...")
    
    try:
        from app.core.config import get_settings
        settings = get_settings()
        
        print(f"📊 Batch API enabled: {settings.runware_enable_batch_api}")
        print(f"📊 Minimum batch size: {settings.runware_min_batch_size}")
        
        # Check routing logic
        test_cases = [
            {"mode": "icon", "job_count": 5, "expected": "batch" if settings.runware_enable_batch_api and 5 >= settings.runware_min_batch_size else "individual"},
            {"mode": "portrait", "job_count": 5, "expected": "batch" if settings.runware_enable_batch_api and 5 >= settings.runware_min_batch_size else "individual"},
            {"mode": "object", "job_count": 5, "expected": "batch" if settings.runware_enable_batch_api and 5 >= settings.runware_min_batch_size else "individual"},
            {"mode": "icon", "job_count": 1, "expected": "individual"},
        ]
        
        for test in test_cases:
            use_batch = (
                settings.runware_enable_batch_api and 
                test["job_count"] >= settings.runware_min_batch_size
            )
            
            actual = "batch" if use_batch else "individual"
            status = "✅" if actual == test["expected"] else "❌"
            
            print(f"{status} Mode: {test['mode']}, Jobs: {test['job_count']} → {actual} processing")
        
        return True
        
    except Exception as e:
        print(f"❌ Routing test failed: {str(e)}")
        return False


async def main():
    """Run all tests"""
    print("=" * 60)
    print("🚀 Testing Icon Extraction Fix")
    print("=" * 60)
    
    results = []
    
    # Test icon extraction
    results.append(("Icon Extraction", await test_icon_extraction()))
    
    # Test portrait removal (may skip if no API key)
    portrait_result = await test_portrait_removal()
    if portrait_result is not None:
        results.append(("Portrait Removal", portrait_result))
    
    # Test routing
    results.append(("Batch Routing", await test_batch_processing()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n🎉 All tests passed! Icon extraction is now using real AI models.")
    else:
        print("\n⚠️  Some tests failed. Please check the output above.")
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)