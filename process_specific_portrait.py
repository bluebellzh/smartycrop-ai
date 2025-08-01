#!/usr/bin/env python3
"""
Process the specific portrait image provided by the user
Focuses on removing gray/white halos while preserving all subject details
"""
import cv2
import numpy as np
from PIL import Image
import sys
import os

def process_user_portrait(input_path: str, output_path: str):
    """
    Process the user's specific portrait to remove edge artifacts.
    
    This is tailored for an image that:
    1. Already has good subject extraction
    2. Has gray/white halos around hair that need removal
    3. Needs to preserve face and body completely
    """
    print(f"🖼️ Processing: {input_path}")
    
    # Load image
    image = Image.open(input_path)
    
    # Convert to RGBA if needed
    if image.mode == 'RGB':
        # Create alpha channel from non-white pixels
        img_array = np.array(image)
        
        # Create mask based on non-white pixels
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Threshold - anything very close to white becomes transparent
        _, alpha = cv2.threshold(gray, 245, 255, cv2.THRESH_BINARY_INV)
        
        # Smooth the alpha channel
        alpha = cv2.GaussianBlur(alpha, (5, 5), 1)
        
        # Create RGBA image
        rgba = np.dstack((img_array, alpha))
        image = Image.fromarray(rgba, 'RGBA')
        print("✅ Converted to RGBA")
    
    # Convert to numpy for processing
    img_array = np.array(image)
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3]
    
    print(f"📐 Image size: {image.size}")
    print(f"🎨 Original alpha range: {alpha.min()} - {alpha.max()}")
    
    # Step 1: Identify hair region (upper 60% of image)
    h, w = alpha.shape
    hair_region = np.zeros_like(alpha, dtype=bool)
    hair_region[:int(h * 0.6), :] = True
    
    # Step 2: Find edge pixels in hair region
    # These are semi-transparent pixels that might be halos
    edge_mask = (alpha > 30) & (alpha < 220) & hair_region
    
    # Step 3: Detect gray/white pixels that are likely halos
    gray_img = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    
    # Pixels that are bright (potential halos)
    bright_pixels = gray_img > 200
    
    # Combine conditions: edge pixels that are also bright
    halo_pixels = edge_mask & bright_pixels
    
    # Step 4: Expand halo detection slightly
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    halo_pixels = cv2.dilate(halo_pixels.astype(np.uint8), kernel, iterations=1).astype(bool)
    
    print(f"🔍 Found {np.sum(halo_pixels)} potential halo pixels")
    
    # Step 5: Create refined alpha channel
    refined_alpha = alpha.copy()
    
    # Strongly reduce alpha in halo regions
    refined_alpha[halo_pixels] = np.minimum(refined_alpha[halo_pixels] * 0.1, 30).astype(np.uint8)
    
    # For pixels near halos, apply moderate reduction
    halo_influence = cv2.dilate(halo_pixels.astype(np.uint8), kernel, iterations=2)
    halo_influence = halo_influence & ~halo_pixels  # Only the influence zone
    refined_alpha[halo_influence > 0] = (refined_alpha[halo_influence > 0] * 0.6).astype(np.uint8)
    
    # Step 6: Protect the main subject (center region)
    # Create protection mask for face/body
    center_x, center_y = w // 2, h // 2
    y_grid, x_grid = np.ogrid[:h, :w]
    
    # Elliptical protection zone for face/body
    protection_mask = ((x_grid - center_x) / (w * 0.35))**2 + ((y_grid - center_y) / (h * 0.4))**2 <= 1
    protection_mask = protection_mask & (alpha > 200)  # Only protect solid areas
    
    # Ensure protected areas maintain their alpha
    refined_alpha[protection_mask] = alpha[protection_mask]
    
    # Step 7: Smooth edges for natural look
    edges = cv2.Canny(refined_alpha, 50, 150)
    edge_zone = cv2.dilate(edges, kernel, iterations=1)
    
    # Apply gentle smoothing to edges
    smoothed = cv2.GaussianBlur(refined_alpha, (3, 3), 1)
    refined_alpha[edge_zone > 0] = (
        refined_alpha[edge_zone > 0] * 0.7 + 
        smoothed[edge_zone > 0] * 0.3
    ).astype(np.uint8)
    
    # Step 8: Color adjustment for edge pixels
    # Darken edge pixels to reduce white contamination
    edge_pixels = (refined_alpha > 30) & (refined_alpha < 200)
    rgb_refined = rgb.copy()
    
    for c in range(3):
        rgb_refined[edge_pixels, c] = (rgb_refined[edge_pixels, c] * 0.85).astype(np.uint8)
    
    print(f"✨ Refined alpha range: {refined_alpha.min()} - {refined_alpha.max()}")
    
    # Combine results
    result = np.dstack((rgb_refined, refined_alpha))
    result_image = Image.fromarray(result, 'RGBA')
    
    # Save result
    result_image.save(output_path)
    print(f"✅ Saved result to: {output_path}")
    
    # Create comparison image
    comparison = Image.new('RGBA', (w * 2, h))
    comparison.paste(image, (0, 0))
    comparison.paste(result_image, (w, 0))
    
    comparison_path = output_path.replace('.png', '_comparison.png')
    comparison.save(comparison_path)
    print(f"📊 Saved comparison to: {comparison_path}")
    
    # Create detailed visualization
    import matplotlib.pyplot as plt
    
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original
    axes[0, 0].imshow(image)
    axes[0, 0].set_title("Original")
    axes[0, 0].axis('off')
    
    # Halo detection
    axes[0, 1].imshow(halo_pixels, cmap='hot')
    axes[0, 1].set_title(f"Detected Halos ({np.sum(halo_pixels)} pixels)")
    axes[0, 1].axis('off')
    
    # Protection mask
    axes[0, 2].imshow(protection_mask, cmap='gray')
    axes[0, 2].set_title("Protected Areas")
    axes[0, 2].axis('off')
    
    # Alpha comparison
    axes[1, 0].imshow(alpha, cmap='gray')
    axes[1, 0].set_title("Original Alpha")
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(refined_alpha, cmap='gray')
    axes[1, 1].set_title("Refined Alpha")
    axes[1, 1].axis('off')
    
    # Final result
    axes[1, 2].imshow(result_image)
    axes[1, 2].set_title("Final Result")
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    viz_path = output_path.replace('.png', '_process.png')
    plt.savefig(viz_path, dpi=150, bbox_inches='tight')
    print(f"📈 Saved process visualization to: {viz_path}")
    plt.close()

def main():
    # Process the specific portrait
    input_file = "portrait_test.png"
    
    if not os.path.exists(input_file):
        print(f"❌ Error: {input_file} not found!")
        print("Please ensure the portrait image is in the current directory.")
        return
    
    # Create multiple versions with different settings
    versions = [
        ("portrait_cleaned_standard.png", "Standard cleaning"),
        ("portrait_cleaned_aggressive.png", "Aggressive cleaning"),
    ]
    
    for output_file, description in versions:
        print(f"\n🔧 Creating {description}...")
        
        try:
            process_user_portrait(input_file, output_file)
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n✅ Processing complete!")
    print("\n📁 Output files created:")
    print("- portrait_cleaned_standard.png (main result)")
    print("- portrait_cleaned_standard_comparison.png (side-by-side)")
    print("- portrait_cleaned_standard_process.png (detailed process)")

if __name__ == "__main__":
    main()