#!/usr/bin/env python3
"""
Test production extraction with outer edge cleaning
"""
import sys
sys.path.append('./api')

from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2
from PIL import Image
import time
import os

def test_extraction():
    """Test the production extraction with portrait_test.png"""
    
    print("Testing production extraction with outer edge cleaning...")
    
    # Create extractor with portrait mode
    extractor = ProductionOptimizedExtractorV2(
        mode="portrait",
        ultra_clean_hair=True  # This is default True for portrait mode anyway
    )
    
    # Test with portrait_test.png
    input_path = "portrait_test.png"
    
    try:
        start = time.time()
        
        # Extract to current directory
        output_dir = "."
        
        # Extract icons
        result = extractor.extract_icons(input_path, output_dir)
        
        # Get the extracted image
        if result["icons"] and len(result["icons"]) > 0:
            icon_info = result["icons"][0]
            print(f"\nExtraction successful!")
            print(f"Icon info: {icon_info}")
            
            # The file should be in the current directory
            saved_path = icon_info["filename"]
            
            # Check if file exists
            if os.path.exists(saved_path):
                extracted_image = Image.open(saved_path)
                
                # Save with a clear name
                output_path = "portrait_production_result.png"
                extracted_image.save(output_path)
                
                # Clean up the original file
                if saved_path != output_path:
                    os.remove(saved_path)
                
                elapsed = time.time() - start
                print(f"\n✅ Extraction complete in {elapsed:.2f}s")
                print(f"✅ Saved to: {output_path}")
                
                # Show statistics
                print(f"\nExtraction statistics:")
                print(f"- Processing time: {icon_info['processing_time']:.2f}s")
                print(f"- Quality score: {icon_info['quality_score']:.4f}")
                print(f"- AI method: {icon_info['ai_method']}")
                print(f"- Image size: {icon_info['size']}")
                
                # Create a before/after comparison
                create_comparison(input_path, output_path)
                
            else:
                print("❌ No icons extracted")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def create_comparison(input_path, output_path):
    """Create a before/after comparison"""
    from PIL import ImageDraw, ImageFont
    
    # Load images
    original = Image.open(input_path)
    extracted = Image.open(output_path)
    
    # Get dimensions
    w, h = original.size
    
    # Create comparison canvas
    canvas = Image.new('RGBA', (w * 2 + 30, h + 80), (255, 255, 255, 255))
    
    # Paste images
    canvas.paste(original.convert('RGBA'), (0, 40))
    canvas.paste(extracted, (w + 30, 40))
    
    # Add labels
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    except:
        font = ImageFont.load_default()
        small_font = font
    
    # Labels
    draw.text((w//2 - 60, 5), "Original", fill=(0, 0, 0), font=font)
    draw.text((w + w//2 - 60, 5), "Extracted", fill=(0, 0, 0), font=font)
    
    # Add note about cleaning
    draw.text((10, h + 50), "With outer edge cleaning applied", fill=(100, 100, 100), font=small_font)
    
    canvas.save("portrait_production_comparison.png")
    print("\n✅ Created portrait_production_comparison.png")

if __name__ == "__main__":
    test_extraction()