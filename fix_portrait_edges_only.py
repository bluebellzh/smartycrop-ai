#!/usr/bin/env python3
"""
Fix Portrait Edges Only - Precise edge cleaning without affecting the main subject
================================================================================
This script ONLY modifies edge pixels, preserving all existing content.
"""
import cv2
import numpy as np
from PIL import Image
import os
import sys

def fix_edges_only(image_path: str, output_path: str):
    """
    Fix ONLY the edges of an already-extracted portrait.
    This preserves all existing pixels and only modifies problematic edges.
    """
    print(f"🔧 Processing: {image_path}")
    
    # Load image
    image = Image.open(image_path)
    
    # Ensure RGBA
    if image.mode != 'RGBA':
        # For RGB, create alpha from non-white pixels
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Create alpha: non-white pixels are opaque
        alpha = np.where(gray < 250, 255, 0).astype(np.uint8)
        
        # Smooth alpha edges
        alpha = cv2.GaussianBlur(alpha, (3, 3), 1)
        
        # Create RGBA
        rgba = np.dstack((img_array, alpha))
        image = Image.fromarray(rgba, 'RGBA')
    
    # Convert to numpy
    img_array = np.array(image)
    rgb = img_array[:, :, :3].copy()
    alpha = img_array[:, :, 3].copy()
    
    original_alpha = alpha.copy()  # Keep original for reference
    
    h, w = alpha.shape
    print(f"📐 Size: {w}x{h}")
    
    # Step 1: Identify problematic edges ONLY
    # We're looking for semi-transparent pixels that are likely halos
    
    # Focus on hair region (top 65% of image)
    hair_region = np.zeros_like(alpha, dtype=bool)
    hair_region[:int(h * 0.65), :] = True
    
    # Find semi-transparent edges (these are the problem areas)
    edge_pixels = (alpha > 30) & (alpha < 200) & hair_region
    
    # Detect light-colored pixels in edge areas
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    light_pixels = gray > 210  # Light gray/white pixels
    
    # The intersection is our target: light-colored semi-transparent edges
    halo_pixels = edge_pixels & light_pixels
    
    # Also check for low saturation (grayish colors)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    low_saturation = hsv[:, :, 1] < 30
    
    # Combine detections
    problem_pixels = halo_pixels | (edge_pixels & low_saturation)
    
    # Expand slightly to catch nearby pixels
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    problem_pixels = cv2.dilate(problem_pixels.astype(np.uint8), kernel, iterations=1).astype(bool)
    
    # But don't touch high-alpha areas (solid parts of the image)
    problem_pixels = problem_pixels & (alpha < 220)
    
    print(f"🔍 Found {np.sum(problem_pixels)} problematic edge pixels")
    
    # Step 2: Modify ONLY the problematic pixels
    modified_alpha = alpha.copy()
    
    # Reduce alpha significantly for problem pixels
    modified_alpha[problem_pixels] = np.minimum(modified_alpha[problem_pixels] * 0.1, 20).astype(np.uint8)
    
    # For pixels adjacent to problem areas, apply gentler reduction
    adjacent_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    adjacent_mask = cv2.dilate(problem_pixels.astype(np.uint8), adjacent_kernel, iterations=1)
    adjacent_mask = adjacent_mask & ~problem_pixels  # Only the ring around problem pixels
    adjacent_mask = adjacent_mask & (alpha < 200)  # Don't touch solid areas
    
    modified_alpha[adjacent_mask > 0] = (modified_alpha[adjacent_mask > 0] * 0.5).astype(np.uint8)
    
    # Step 3: Smooth the transition
    # Only smooth where we made changes
    changed_mask = np.abs(modified_alpha.astype(int) - original_alpha.astype(int)) > 10
    
    if np.any(changed_mask):
        # Create smooth transition
        smooth_kernel = np.ones((3, 3), np.float32) / 9
        smoothed = cv2.filter2D(modified_alpha, -1, smooth_kernel)
        
        # Apply smoothing only to changed areas
        edge_zone = cv2.dilate(changed_mask.astype(np.uint8), kernel, iterations=1)
        modified_alpha[edge_zone > 0] = smoothed[edge_zone > 0]
    
    # Step 4: Darken edge colors to reduce contamination
    # Only modify colors where we changed alpha
    modified_rgb = rgb.copy()
    color_adjust_mask = problem_pixels | (adjacent_mask > 0)
    
    if np.any(color_adjust_mask):
        # Darken to remove white/gray contamination
        for c in range(3):
            modified_rgb[color_adjust_mask, c] = (modified_rgb[color_adjust_mask, c] * 0.7).astype(np.uint8)
    
    # Step 5: Final cleanup - remove very small isolated pixels
    # This helps clean up any tiny artifacts
    isolated = (modified_alpha > 0) & (modified_alpha < 50)
    kernel_small = np.ones((2, 2), np.uint8)
    opened = cv2.morphologyEx(modified_alpha, cv2.MORPH_OPEN, kernel_small)
    
    # Remove pixels that disappeared after opening (they were isolated)
    to_remove = isolated & (opened == 0)
    modified_alpha[to_remove] = 0
    
    print(f"✂️ Modified {np.sum(changed_mask)} pixels total")
    
    # Combine result
    result = np.dstack((modified_rgb, modified_alpha))
    result_image = Image.fromarray(result, 'RGBA')
    
    # Save
    result_image.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create visualization showing what was changed
    viz_path = output_path.replace('.png', '_changes.png')
    visualize_changes(original_alpha, modified_alpha, problem_pixels, viz_path)
    
    return result_image

def visualize_changes(original_alpha, modified_alpha, problem_mask, output_path):
    """Create a visualization of what pixels were modified."""
    import matplotlib.pyplot as plt
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # Original alpha
    axes[0].imshow(original_alpha, cmap='gray')
    axes[0].set_title('Original Alpha')
    axes[0].axis('off')
    
    # Problem pixels detected
    axes[1].imshow(problem_mask, cmap='hot')
    axes[1].set_title(f'Detected Problems ({np.sum(problem_mask)} pixels)')
    axes[1].axis('off')
    
    # Modified alpha
    axes[2].imshow(modified_alpha, cmap='gray')
    axes[2].set_title('Modified Alpha')
    axes[2].axis('off')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"📊 Saved change visualization: {output_path}")

def main():
    # Process the test images
    test_files = [
        "portrait_test.png",
        "ai_refined_birefnet_recommended.png",
        "ai_refined_enhanced_rembg.png"
    ]
    
    # Create output directory
    output_dir = "edge_fix_only_output"
    os.makedirs(output_dir, exist_ok=True)
    
    print("🎯 Edge-Only Fixing - Preserves all existing content\n")
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n{'='*60}")
            base_name = os.path.splitext(test_file)[0]
            output_path = os.path.join(output_dir, f"{base_name}_edges_fixed.png")
            
            try:
                # Process
                result = fix_edges_only(test_file, output_path)
                
                # Create side-by-side comparison
                original = Image.open(test_file)
                if original.mode != 'RGBA':
                    original = original.convert('RGBA')
                
                width = original.width
                height = original.height
                
                comparison = Image.new('RGBA', (width * 2, height))
                comparison.paste(original, (0, 0))
                comparison.paste(result, (width, 0))
                
                comp_path = os.path.join(output_dir, f"{base_name}_before_after.png")
                comparison.save(comp_path)
                print(f"🖼️ Saved comparison: {comp_path}")
                
            except Exception as e:
                print(f"❌ Error processing {test_file}: {e}")
                import traceback
                traceback.print_exc()
    
    print(f"\n{'='*60}")
    print(f"✅ Complete! Check '{output_dir}' for results")
    print("\nFiles created:")
    print("- *_edges_fixed.png (processed images)")
    print("- *_before_after.png (side-by-side comparisons)")
    print("- *_changes.png (visualization of modified pixels)")

if __name__ == "__main__":
    main()