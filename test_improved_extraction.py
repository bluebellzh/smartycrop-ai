#!/usr/bin/env python3
"""
Test script for improved icon extraction with internal detail preservation
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from pure_ai_icon_extractor_improved import ImprovedAIIconExtractor

def test_extraction():
    """Test the improved extraction on a sample image"""
    
    # Find a test image
    test_images = [
        "test-image.png",
        "test_image.png", 
        "sample.png",
        "icons.png"
    ]
    
    test_image = None
    for img in test_images:
        if os.path.exists(img):
            test_image = img
            break
    
    if not test_image:
        print("❌ No test image found. Please provide an image file.")
        print("   You can use: python test_improved_extraction.py <image_file>")
        return
    
    print(f"🧪 Testing improved extraction on: {test_image}")
    print("=" * 60)
    
    # Create extractor
    extractor = ImprovedAIIconExtractor(ai_quality="high_quality")
    
    # Extract icons
    output_dir = "test_improved_output"
    metadata = extractor.extract_icons(test_image, output_dir)
    
    print("\n📊 Extraction Results:")
    print(f"   Total icons: {metadata['extraction_info']['total_icons']}")
    print(f"   Processing time: {metadata['extraction_info']['processing_time']:.2f}s")
    print(f"   Detail preservation: {metadata['quality_metrics']['detail_preservation']}")
    
    # Check if internal details were preserved
    if metadata['icons']:
        print("\n🔍 Icon Details:")
        for i, icon in enumerate(metadata['icons'][:5]):  # Show first 5
            print(f"   {icon['name']}: coverage={icon['coverage']:.2f}, preserved={icon.get('detail_preserved', False)}")
    
    print(f"\n✅ Test complete! Check output in: {output_dir}/")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Use provided image
        test_image = sys.argv[1]
        if os.path.exists(test_image):
            extractor = ImprovedAIIconExtractor(ai_quality="high_quality")
            extractor.extract_icons(test_image, "test_improved_output")
        else:
            print(f"❌ Image not found: {test_image}")
    else:
        test_extraction()