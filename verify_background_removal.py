#!/usr/bin/env python3
"""Verify background removal is working correctly"""

from PIL import Image
import numpy as np
from pathlib import Path

# Import the original AI extractor
from api.pure_ai_icon_extractor import PureAIIconExtractor

def test_background_removal():
    """Test background removal on a simple image"""
    
    print("Testing Original PureAIIconExtractor...")
    
    # Check if test image exists
    test_image = Path("test_basic_no_params.png")
    if not test_image.exists():
        print("❌ Test image not found!")
        # Try another test image
        test_image = Path("portrait.jpeg")
        if not test_image.exists():
            print("❌ No suitable test image found!")
            return
    
    # Create output directory
    output_dir = Path("test_output_original")
    output_dir.mkdir(exist_ok=True)
    
    # Create extractor
    extractor = PureAIIconExtractor(
        grid_size=(3, 3),
        ai_quality="ultra"
    )
    
    print(f"📷 Processing: {test_image}")
    
    try:
        # Extract icons
        results = extractor.extract_icons(str(test_image), str(output_dir))
        
        print(f"✅ Extraction completed!")
        print(f"📊 Results: {len(results)} icons extracted")
        
        # Check if any icons were extracted
        if len(results) == 0:
            print("❌ No icons were extracted!")
            
            # Check metadata
            metadata_file = output_dir / "ai_extraction_metadata.json"
            if metadata_file.exists():
                import json
                with open(metadata_file) as f:
                    metadata = json.load(f)
                    
                print("\n📋 Metadata:")
                print(f"  - Total icons attempted: {metadata.get('extraction_info', {}).get('total_icons', 0)}")
                print(f"  - Background type: {metadata.get('ai_background_analysis', {}).get('type', 'unknown')}")
                print(f"  - Black background detected: {metadata.get('ai_background_analysis', {}).get('processing_hints', {}).get('primary_bg_color', []) == [0, 0, 0]}")
        else:
            # Check the first icon
            first_icon = list(output_dir.glob("icons/ai_icon_*.png"))[0]
            img = Image.open(first_icon)
            arr = np.array(img)
            
            # Check if background was removed (alpha channel)
            if arr.shape[2] == 4:
                alpha = arr[:,:,3]
                transparent_pixels = np.sum(alpha < 128)
                total_pixels = alpha.size
                transparency_ratio = transparent_pixels / total_pixels
                
                print(f"\n🔍 Background removal check:")
                print(f"  - Image has alpha channel: ✅")
                print(f"  - Transparency ratio: {transparency_ratio:.2%}")
                print(f"  - Background removed: {'✅' if transparency_ratio > 0.1 else '❌'}")
            else:
                print("❌ No alpha channel - background not removed!")
                
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_background_removal()