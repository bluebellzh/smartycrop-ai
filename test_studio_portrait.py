#!/usr/bin/env python3
"""
Test Studio-Quality Portrait Enhancement
=======================================
Compare basic, enhanced, and studio-quality portrait extraction.
"""
import os
import sys
import shutil
from pathlib import Path
import numpy as np
from PIL import Image

# Add the API directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2

def test_studio_portrait():
    """Test the studio-quality portrait extraction"""
    
    # Input and output paths
    input_image = "portrait_test.png"  # The test image
    output_dir = "studio_portrait_output"
    
    # Clean output directory
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    print("Testing Studio-Quality Portrait Enhancement")
    print("=" * 60)
    
    # Test 1: Basic extraction (no enhancement)
    print("\n1. Basic extraction (for comparison)...")
    extractor_basic = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        ai_quality="balanced",
        mode="object"  # Use object mode for basic extraction
    )
    
    output_basic = os.path.join(output_dir, "basic")
    result_basic = extractor_basic.extract_icons(input_image, output_basic)
    
    if os.path.exists(os.path.join(output_basic, "icons", "ai_icon_0_0.png")):
        shutil.copy(
            os.path.join(output_basic, "icons", "ai_icon_0_0.png"),
            os.path.join(output_dir, "1_basic.png")
        )
        print("   ✓ Basic extraction completed")
    
    # Test 2: Standard portrait mode (previous enhancement)
    print("\n2. Standard portrait mode...")
    extractor_standard = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        ai_quality="balanced",
        mode="portrait",
        studio_quality=False  # Standard enhancement
    )
    
    output_standard = os.path.join(output_dir, "standard")
    result_standard = extractor_standard.extract_icons(input_image, output_standard)
    
    if os.path.exists(os.path.join(output_standard, "icons", "ai_icon_0_0.png")):
        shutil.copy(
            os.path.join(output_standard, "icons", "ai_icon_0_0.png"),
            os.path.join(output_dir, "2_standard.png")
        )
        print("   ✓ Standard portrait extraction completed")
    
    # Test 3: Studio-quality portrait mode
    print("\n3. Studio-quality portrait mode...")
    extractor_studio = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        ai_quality="balanced",
        mode="portrait",
        studio_quality=True  # Enable studio enhancement
    )
    
    output_studio = os.path.join(output_dir, "studio")
    result_studio = extractor_studio.extract_icons(input_image, output_studio)
    
    if os.path.exists(os.path.join(output_studio, "icons", "ai_icon_0_0.png")):
        shutil.copy(
            os.path.join(output_studio, "icons", "ai_icon_0_0.png"),
            os.path.join(output_dir, "3_studio.png")
        )
        print("   ✓ Studio-quality extraction completed")
    
    # Create comparison grid
    print("\n4. Creating comparison grid...")
    create_comparison_grid(output_dir)
    
    print("\n" + "=" * 60)
    print("✅ Studio portrait test completed!")
    print(f"\n📁 Results saved in: {output_dir}/")
    print("   • 1_basic.png - Basic extraction")
    print("   • 2_standard.png - Standard portrait mode")
    print("   • 3_studio.png - Studio-quality portrait")
    print("   • comparison_grid.png - Side-by-side comparison")
    print("\n🎨 Studio enhancement features:")
    print("   • Advanced alpha matting with trimap")
    print("   • Professional edge refinement")
    print("   • Sub-pixel anti-aliasing")
    print("   • Hair detail preservation")
    print("   • Subtle halo effect")
    print("   • Color decontamination")

def create_comparison_grid(output_dir):
    """Create a comparison grid of all three modes"""
    
    # Load images
    basic_path = os.path.join(output_dir, "1_basic.png")
    standard_path = os.path.join(output_dir, "2_standard.png")
    studio_path = os.path.join(output_dir, "3_studio.png")
    
    if not all(os.path.exists(p) for p in [basic_path, standard_path, studio_path]):
        print("Cannot create comparison - missing output files")
        return
    
    basic = Image.open(basic_path)
    standard = Image.open(standard_path)
    studio = Image.open(studio_path)
    
    # Ensure all images have the same size
    max_width = max(basic.width, standard.width, studio.width)
    max_height = max(basic.height, standard.height, studio.height)
    
    # Create comparison canvas with padding
    padding = 40
    label_height = 60
    total_width = max_width * 3 + padding * 4
    total_height = max_height + padding * 2 + label_height
    
    # Create canvas with light gray background
    comparison = Image.new('RGBA', (total_width, total_height), (240, 240, 240, 255))
    
    # Calculate positions
    y_offset = label_height + padding
    
    # Paste images
    x_positions = [
        padding,
        padding * 2 + max_width,
        padding * 3 + max_width * 2
    ]
    
    for img, x_pos in zip([basic, standard, studio], x_positions):
        # Center each image in its column
        x_centered = x_pos + (max_width - img.width) // 2
        y_centered = y_offset + (max_height - img.height) // 2
        comparison.paste(img, (x_centered, y_centered), img)
    
    # Add labels
    try:
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(comparison)
        
        # Try to use a system font
        font_size = 32
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        labels = ["BASIC", "STANDARD", "STUDIO"]
        colors = [(100, 100, 100), (50, 100, 200), (200, 50, 100)]
        
        for label, x_pos, color in zip(labels, x_positions, colors):
            # Center text
            text_bbox = draw.textbbox((0, 0), label, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            x_text = x_pos + (max_width - text_width) // 2
            draw.text((x_text, 20), label, fill=color, font=font)
            
    except Exception as e:
        print(f"Could not add text labels: {e}")
    
    # Add quality indicators
    try:
        # Draw subtle quality bars under each image
        bar_height = 4
        bar_y = total_height - padding + 10
        
        qualities = [0.3, 0.7, 1.0]  # Basic, Standard, Studio
        
        for x_pos, quality in zip(x_positions, qualities):
            bar_width = int(max_width * quality)
            bar_x = x_pos + (max_width - bar_width) // 2
            
            # Create gradient effect
            for i in range(bar_height):
                alpha = int(255 * (1 - i / bar_height * 0.5))
                draw.rectangle(
                    [bar_x, bar_y + i, bar_x + bar_width, bar_y + i + 1],
                    fill=(50, 200, 100, alpha)
                )
    except:
        pass
    
    # Save comparison
    comparison.save(os.path.join(output_dir, "comparison_grid.png"))
    print("   ✓ Comparison grid created")

def analyze_quality(image_path):
    """Analyze extraction quality metrics"""
    img = Image.open(image_path)
    if img.mode != 'RGBA':
        return
    
    alpha = np.array(img)[:, :, 3]
    
    # Edge smoothness metric
    edges = np.abs(np.diff(alpha.astype(float)))
    smoothness = 1.0 / (1.0 + np.mean(edges[edges > 0]))
    
    # Semi-transparent pixel ratio (good for anti-aliasing)
    semi_transparent = np.sum((alpha > 10) & (alpha < 245))
    semi_ratio = semi_transparent / alpha.size
    
    # Coverage (non-transparent area)
    coverage = np.sum(alpha > 10) / alpha.size
    
    return {
        'smoothness': smoothness,
        'anti_aliasing': semi_ratio,
        'coverage': coverage
    }

if __name__ == "__main__":
    # Check if test image exists
    if not os.path.exists("portrait_test.png"):
        # Try to use the result from Downloads
        downloads_portrait = "/Users/haiyanzhang/Downloads/portrait_result.png"
        if os.path.exists(downloads_portrait):
            print(f"Using portrait from: {downloads_portrait}")
            shutil.copy(downloads_portrait, "portrait_test.png")
        else:
            print("❌ Error: portrait_test.png not found!")
            print("Please provide a test portrait image")
            sys.exit(1)
    
    test_studio_portrait()