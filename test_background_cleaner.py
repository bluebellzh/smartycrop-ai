#!/usr/bin/env python3
"""
Test the hair background cleaner
"""
import os
import sys
import shutil
from PIL import Image, ImageDraw
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Add the API directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from hair_background_cleaner import HairBackgroundCleaner

def test_background_cleaner():
    """Test the background cleaner"""
    
    # Input path
    input_image = "studio_portrait_output/1_basic.png"
    
    if not os.path.exists(input_image):
        print("❌ Error: Basic portrait not found.")
        return
    
    print("🎯 Testing Hair Background Cleaner")
    print("=" * 50)
    
    # Create output directory
    output_dir = "background_cleaner_output"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    # Load image
    basic_img = Image.open(input_image)
    basic_img.save(os.path.join(output_dir, "1_original.png"))
    
    # Apply background cleaning
    print("\n1. Applying background cleaning...")
    cleaner = HairBackgroundCleaner()
    cleaned = cleaner.clean_background(basic_img)
    cleaned.save(os.path.join(output_dir, "2_cleaned.png"))
    print("   ✓ Background cleaned")
    
    # Create visualization of what was removed
    print("\n2. Creating removal visualization...")
    create_removal_visualization(basic_img, cleaned, output_dir)
    
    # Create comparison
    print("\n3. Creating comparison...")
    create_comparison(basic_img, cleaned, output_dir)
    
    # Analyze results
    print("\n4. Analyzing results...")
    analyze_cleaning(basic_img, cleaned)
    
    print("\n✅ Background cleaner test complete!")
    print(f"\n📁 Results saved in: {output_dir}/")
    print("   • 1_original.png - Original")
    print("   • 2_cleaned.png - Background cleaned")
    print("   • comparison.png - Side-by-side comparison")
    print("   • removal_mask.png - What was removed (red)")

def create_removal_visualization(original: Image.Image, cleaned: Image.Image, output_dir: str):
    """Visualize what pixels were removed"""
    
    # Convert to arrays
    orig_array = np.array(original)
    clean_array = np.array(cleaned)
    
    # Find removed pixels
    removed = (orig_array[:, :, 3] > 0) & (clean_array[:, :, 3] == 0)
    
    # Create visualization
    vis = orig_array.copy()
    
    # Make removed pixels red
    vis[removed, 0] = 255  # Red channel
    vis[removed, 1] = 0    # Green channel
    vis[removed, 2] = 0    # Blue channel
    vis[removed, 3] = 255  # Full opacity
    
    # Save
    Image.fromarray(vis).save(os.path.join(output_dir, "removal_mask.png"))
    print("   ✓ Removal visualization created")

def create_comparison(original: Image.Image, cleaned: Image.Image, output_dir: str):
    """Create side-by-side comparison with annotations"""
    
    width = original.width
    height = original.height
    
    # Create canvas
    comparison = Image.new('RGBA', (width * 2 + 60, height + 100), (240, 240, 240, 255))
    
    # Paste images
    comparison.paste(original, (0, 50), original)
    comparison.paste(cleaned, (width + 60, 50), cleaned)
    
    # Add labels and circles to highlight changes
    draw = ImageDraw.Draw(comparison)
    
    try:
        from PIL import ImageFont
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
            small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
        except:
            font = ImageFont.load_default()
            small_font = font
    except:
        font = None
        small_font = None
    
    # Labels
    if font:
        draw.text((width//2 - 80, 10), "BEFORE", fill=(150, 50, 50), font=font)
        draw.text((width + 60 + width//2 - 80, 10), "AFTER", fill=(50, 150, 50), font=font)
    
    # Draw circles around key areas
    # Top of hair
    circle_y = 100
    circle_x = width // 2
    circle_r = 60
    
    # Before circle (red)
    draw.ellipse([circle_x - circle_r, circle_y - circle_r, 
                  circle_x + circle_r, circle_y + circle_r], 
                 outline=(255, 0, 0), width=3)
    
    # After circle (green)
    draw.ellipse([width + 60 + circle_x - circle_r, circle_y - circle_r, 
                  width + 60 + circle_x + circle_r, circle_y + circle_r], 
                 outline=(0, 255, 0), width=3)
    
    # Add text
    if small_font:
        draw.text((10, height + 60), 
                 "Gray halos around hair edges", 
                 fill=(100, 100, 100), font=small_font)
        draw.text((width + 70, height + 60), 
                 "Clean background, hair preserved", 
                 fill=(0, 150, 0), font=small_font)
    
    comparison.save(os.path.join(output_dir, "comparison.png"))
    print("   ✓ Comparison created")

def analyze_cleaning(original: Image.Image, cleaned: Image.Image):
    """Analyze cleaning results"""
    
    orig_array = np.array(original)
    clean_array = np.array(cleaned)
    
    orig_alpha = orig_array[:, :, 3]
    clean_alpha = clean_array[:, :, 3]
    
    h, w = orig_alpha.shape
    
    # Overall changes
    pixels_removed = np.sum((orig_alpha > 0) & (clean_alpha == 0))
    
    # Changes by region
    # Top region (hair area)
    top_region_orig = orig_alpha[:int(h * 0.5), :]
    top_region_clean = clean_alpha[:int(h * 0.5), :]
    top_removed = np.sum((top_region_orig > 0) & (top_region_clean == 0))
    
    # Bottom region (face/body)
    bottom_region_orig = orig_alpha[int(h * 0.5):, :]
    bottom_region_clean = clean_alpha[int(h * 0.5):, :]
    bottom_removed = np.sum((bottom_region_orig > 0) & (bottom_region_clean == 0))
    
    print("\n📊 Cleaning Analysis:")
    print(f"   Total pixels removed: {pixels_removed:,}")
    print(f"   Removed from top half: {top_removed:,}")
    print(f"   Removed from bottom half: {bottom_removed:,}")
    print(f"   Face protection rate: {100 - (bottom_removed / max(1, np.sum(bottom_region_orig > 0)) * 100):.1f}%")

if __name__ == "__main__":
    test_background_cleaner()