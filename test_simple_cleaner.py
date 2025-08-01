#!/usr/bin/env python3
"""
Test the simple hair cleaner
"""
import os
import sys
import shutil
from PIL import Image
import numpy as np
import logging

# Configure logging to see debug output
logging.basicConfig(level=logging.INFO)

# Add the API directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from simple_hair_cleaner import SimpleHairCleaner

def test_simple_cleaner():
    """Test the simple hair cleaner"""
    
    # Input path
    input_image = "studio_portrait_output/1_basic.png"
    
    if not os.path.exists(input_image):
        print("❌ Error: Basic portrait not found.")
        return
    
    print("🧹 Testing Simple Hair Cleaner")
    print("=" * 50)
    
    # Create output directory
    output_dir = "simple_cleaner_output"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    # Load image
    basic_img = Image.open(input_image)
    basic_img.save(os.path.join(output_dir, "1_original.png"))
    
    # Apply simple cleaning
    print("\n1. Applying simple hair cleaning...")
    cleaner = SimpleHairCleaner()
    cleaned = cleaner.clean_hair(basic_img)
    cleaned.save(os.path.join(output_dir, "2_cleaned.png"))
    print("   ✓ Hair cleaned")
    
    # Test with different thresholds
    print("\n2. Testing different brightness thresholds...")
    thresholds = [160, 170, 180, 190, 200]
    
    for i, threshold in enumerate(thresholds):
        cleaner_test = SimpleHairCleaner()
        cleaner_test.brightness_threshold = threshold
        cleaned_test = cleaner_test.clean_hair(basic_img)
        cleaned_test.save(os.path.join(output_dir, f"threshold_{threshold}.png"))
        print(f"   ✓ Threshold {threshold} tested")
    
    # Create comparison
    print("\n3. Creating visual comparison...")
    create_threshold_comparison(basic_img, output_dir, thresholds)
    
    # Analyze best result
    print("\n4. Analyzing results...")
    analyze_cleaning(basic_img, cleaned)
    
    print("\n✅ Simple cleaner test complete!")
    print(f"\n📁 Results saved in: {output_dir}/")
    print("   • 1_original.png - Original")
    print("   • 2_cleaned.png - Default cleaning (180 threshold)")
    print("   • threshold_*.png - Different threshold tests")
    print("   • threshold_comparison.png - Visual comparison")
    print("\n💡 Lower thresholds = more aggressive removal")

def create_threshold_comparison(original: Image.Image, output_dir: str, thresholds: list):
    """Create comparison of different thresholds"""
    
    # Load all threshold results
    images = [original]
    for threshold in thresholds:
        img = Image.open(os.path.join(output_dir, f"threshold_{threshold}.png"))
        images.append(img)
    
    # Focus on hair region
    h, w = original.size
    hair_region = (int(w * 0.2), 0, int(w * 0.8), int(h * 0.4))
    
    # Crop all images
    crops = [img.crop(hair_region) for img in images]
    
    # Create grid
    crop_w, crop_h = crops[0].size
    grid_w = crop_w * 3
    grid_h = crop_h * 2 + 60
    
    grid = Image.new('RGBA', (grid_w, grid_h), (240, 240, 240, 255))
    
    # Place images
    positions = [
        (0, 30),  # Original
        (crop_w, 30),  # 160
        (crop_w * 2, 30),  # 170
        (0, crop_h + 60),  # 180
        (crop_w, crop_h + 60),  # 190
        (crop_w * 2, crop_h + 60),  # 200
    ]
    
    labels = ["ORIGINAL", "160", "170", "180", "190", "200"]
    
    for crop, pos, label in zip(crops, positions, labels):
        grid.paste(crop, pos, crop)
        
        # Add labels
        try:
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(grid)
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
            except:
                font = ImageFont.load_default()
            
            text_x = pos[0] + crop_w // 2 - 40
            text_y = pos[1] - 25
            draw.text((text_x, text_y), label, fill=(50, 50, 50), font=font)
        except:
            pass
    
    grid.save(os.path.join(output_dir, "threshold_comparison.png"))
    print("   ✓ Threshold comparison created")

def analyze_cleaning(original: Image.Image, cleaned: Image.Image):
    """Analyze the cleaning results"""
    
    orig_array = np.array(original)
    clean_array = np.array(cleaned)
    
    orig_alpha = orig_array[:, :, 3]
    clean_alpha = clean_array[:, :, 3]
    
    h, w = orig_alpha.shape
    
    # Hair region analysis
    hair_region = orig_alpha[:int(h * 0.5), :]
    hair_clean = clean_alpha[:int(h * 0.5), :]
    
    pixels_removed = np.sum((hair_region > 0) & (hair_clean == 0))
    
    print("\n📊 Cleaning Analysis:")
    print(f"   Pixels removed in hair region: {pixels_removed:,}")
    print(f"   Percentage removed: {pixels_removed / np.sum(hair_region > 0) * 100:.1f}%")
    
    # Check face protection
    face_region = orig_alpha[int(h * 0.5):, :]
    face_clean = clean_alpha[int(h * 0.5):, :]
    face_removed = np.sum((face_region > 0) & (face_clean == 0))
    
    print(f"   Face protection rate: {100 - (face_removed / max(1, np.sum(face_region > 0)) * 100):.1f}%")

if __name__ == "__main__":
    test_simple_cleaner()