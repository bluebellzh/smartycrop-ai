#!/usr/bin/env python3
"""
Test script for Portrait Hair Refinement V2
==========================================
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from PIL import Image
import numpy as np
import matplotlib.pyplot as plt
from portrait_hair_refinement_v2 import PortraitHairRefinementV2
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TEST-HAIR-REFINEMENT")

def create_comparison_visualization(original: Image.Image, refined: Image.Image, 
                                  output_path: str = "hair_refinement_comparison.png"):
    """Create a detailed comparison visualization"""
    
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original image
    axes[0, 0].imshow(original)
    axes[0, 0].set_title("Original (AI Extracted)")
    axes[0, 0].axis('off')
    
    # Refined image
    axes[0, 1].imshow(refined)
    axes[0, 1].set_title("Refined (Hair Enhanced)")
    axes[0, 1].axis('off')
    
    # Difference visualization
    orig_array = np.array(original)
    refined_array = np.array(refined)
    
    # Alpha channel comparison
    orig_alpha = orig_array[:, :, 3]
    refined_alpha = refined_array[:, :, 3]
    
    axes[0, 2].imshow(orig_alpha, cmap='gray')
    axes[0, 2].set_title("Original Alpha Channel")
    axes[0, 2].axis('off')
    
    axes[1, 0].imshow(refined_alpha, cmap='gray')
    axes[1, 0].set_title("Refined Alpha Channel")
    axes[1, 0].axis('off')
    
    # Alpha difference
    alpha_diff = np.abs(refined_alpha.astype(float) - orig_alpha.astype(float))
    axes[1, 1].imshow(alpha_diff, cmap='hot')
    axes[1, 1].set_title("Alpha Channel Changes")
    axes[1, 1].axis('off')
    
    # Edge detail comparison
    # Extract a region with hair for detailed view
    h, w = orig_array.shape[:2]
    # Top region where hair typically is
    detail_region = (slice(0, h//3), slice(w//3, 2*w//3))
    
    # Create zoomed comparison
    orig_detail = original.crop((w//3, 0, 2*w//3, h//3))
    refined_detail = refined.crop((w//3, 0, 2*w//3, h//3))
    
    # Combine for side-by-side
    detail_width = orig_detail.width
    detail_height = orig_detail.height
    combined_detail = Image.new('RGBA', (detail_width * 2, detail_height))
    combined_detail.paste(orig_detail, (0, 0))
    combined_detail.paste(refined_detail, (detail_width, 0))
    
    axes[1, 2].imshow(combined_detail)
    axes[1, 2].set_title("Hair Detail (Original | Refined)")
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    logger.info(f"Saved comparison to: {output_path}")

def analyze_improvements(original: Image.Image, refined: Image.Image):
    """Analyze and report improvements"""
    
    orig_array = np.array(original)
    refined_array = np.array(refined)
    
    orig_alpha = orig_array[:, :, 3]
    refined_alpha = refined_array[:, :, 3]
    
    # Calculate metrics
    # 1. Edge pixels (semi-transparent)
    orig_edges = np.sum((orig_alpha > 20) & (orig_alpha < 235))
    refined_edges = np.sum((refined_alpha > 20) & (refined_alpha < 235))
    
    # 2. Fully opaque pixels
    orig_opaque = np.sum(orig_alpha > 250)
    refined_opaque = np.sum(refined_alpha > 250)
    
    # 3. Halo pixels (light semi-transparent)
    # Detect light pixels with low alpha
    orig_rgb = orig_array[:, :, :3]
    refined_rgb = refined_array[:, :, :3]
    
    orig_gray = np.mean(orig_rgb, axis=2)
    refined_gray = np.mean(refined_rgb, axis=2)
    
    orig_halos = np.sum((orig_alpha > 30) & (orig_alpha < 150) & (orig_gray > 200))
    refined_halos = np.sum((refined_alpha > 30) & (refined_alpha < 150) & (refined_gray > 200))
    
    print("\n=== Hair Refinement Analysis ===")
    print(f"Edge pixels: {orig_edges:,} → {refined_edges:,} ({(refined_edges/orig_edges-1)*100:+.1f}%)")
    print(f"Opaque pixels: {orig_opaque:,} → {refined_opaque:,} ({(refined_opaque/orig_opaque-1)*100:+.1f}%)")
    print(f"Halo pixels: {orig_halos:,} → {refined_halos:,} ({(refined_halos/orig_halos-1)*100:+.1f}%)")
    
    # 4. Alpha channel statistics
    print("\nAlpha Channel Statistics:")
    print(f"Original - Mean: {orig_alpha.mean():.1f}, Std: {orig_alpha.std():.1f}")
    print(f"Refined  - Mean: {refined_alpha.mean():.1f}, Std: {refined_alpha.std():.1f}")
    
    return {
        'edge_improvement': (refined_edges / orig_edges - 1) * 100,
        'halo_reduction': (refined_halos / orig_halos - 1) * 100,
        'contrast_improvement': refined_alpha.std() / orig_alpha.std()
    }

def test_portrait_refinement(image_path: str):
    """Test the portrait hair refinement"""
    
    logger.info(f"Testing portrait hair refinement on: {image_path}")
    
    # Load image
    try:
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            logger.warning("Converting image to RGBA")
            image = image.convert('RGBA')
    except Exception as e:
        logger.error(f"Failed to load image: {e}")
        return
    
    # Create processor
    processor = PortraitHairRefinementV2()
    
    # Process image
    logger.info("Processing image...")
    refined = processor.refine_portrait_hair(image)
    
    # Save results
    base_name = os.path.splitext(os.path.basename(image_path))[0]
    output_dir = "hair_refinement_output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Save refined image
    refined_path = os.path.join(output_dir, f"{base_name}_refined.png")
    refined.save(refined_path)
    logger.info(f"Saved refined image to: {refined_path}")
    
    # Create comparison
    comparison_path = os.path.join(output_dir, f"{base_name}_comparison.png")
    create_comparison_visualization(image, refined, comparison_path)
    
    # Analyze improvements
    metrics = analyze_improvements(image, refined)
    
    # Create a simple before/after visualization
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 8))
    
    ax1.imshow(image)
    ax1.set_title("Before: AI Extracted", fontsize=14)
    ax1.axis('off')
    
    ax2.imshow(refined)
    ax2.set_title("After: Hair Refined", fontsize=14)
    ax2.axis('off')
    
    # Add metrics text
    metrics_text = f"Edge Detail: {metrics['edge_improvement']:+.1f}%\n"
    metrics_text += f"Halo Reduction: {metrics['halo_reduction']:.1f}%\n"
    metrics_text += f"Contrast: {metrics['contrast_improvement']:.2f}x"
    
    fig.text(0.5, 0.02, metrics_text, ha='center', fontsize=12, 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    simple_path = os.path.join(output_dir, f"{base_name}_before_after.png")
    plt.savefig(simple_path, dpi=150, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    logger.info(f"Saved before/after to: {simple_path}")
    
    return refined, metrics

def main():
    """Main test function"""
    
    # Check if image path provided
    if len(sys.argv) < 2:
        # Try to use a test image if available
        test_images = [
            "portrait_test.png",
            "test_portrait.png",
            "sample_portrait.png"
        ]
        
        image_path = None
        for test_img in test_images:
            if os.path.exists(test_img):
                image_path = test_img
                break
        
        if not image_path:
            print("Usage: python test_portrait_hair_refinement.py <portrait_image.png>")
            print("\nNo test image found. Please provide a portrait image with alpha channel.")
            sys.exit(1)
    else:
        image_path = sys.argv[1]
    
    # Run test
    refined, metrics = test_portrait_refinement(image_path)
    
    if refined:
        print("\n✅ Portrait hair refinement completed successfully!")
        print(f"Check the 'hair_refinement_output' directory for results.")

if __name__ == "__main__":
    main()