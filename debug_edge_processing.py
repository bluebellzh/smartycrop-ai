#!/usr/bin/env python3
"""
Debug version to visualize edge processing steps
"""

from rembg import remove, new_session
from PIL import Image, ImageFilter
import numpy as np
import cv2
import matplotlib.pyplot as plt

def debug_edge_processing(image_path):
    """Process image with debug output at each step"""
    
    # Load image
    img = Image.open(image_path)
    session = new_session('u2net_human_seg')
    
    print("1. Removing background...")
    output = remove(img, session=session)
    output.save("debug_1_raw_removal.png")
    
    # Get alpha before processing
    alpha_before = np.array(output)[:,:,3]
    
    # Apply edge processing
    img_array = np.array(output)
    alpha = img_array[:,:,3].copy()
    original_alpha = alpha.copy()
    
    print("2. Creating edge zones...")
    # Edge detection
    edges = cv2.Canny(alpha, 50, 150)
    cv2.imwrite("debug_2_edges.png", edges)
    
    # Create zones
    kernel_small = np.ones((3,3), np.uint8)
    kernel_medium = np.ones((5,5), np.uint8)
    kernel_large = np.ones((7,7), np.uint8)
    
    edge_zone_1 = cv2.dilate(edges, kernel_small, iterations=1)
    edge_zone_2 = cv2.dilate(edges, kernel_medium, iterations=2)
    edge_zone_3 = cv2.dilate(edges, kernel_large, iterations=3)
    
    # Visualize zones
    zones_viz = np.zeros_like(alpha)
    zones_viz[edge_zone_3 > 0] = 85
    zones_viz[edge_zone_2 > 0] = 170
    zones_viz[edge_zone_1 > 0] = 255
    cv2.imwrite("debug_3_zones.png", zones_viz)
    
    print("3. Applying graduated transparency...")
    alpha_float = alpha.astype(float)
    
    # Apply graduated transparency
    mask_outer = (edge_zone_3 > 0) & (edge_zone_2 == 0)
    alpha_float[mask_outer] *= 0.3
    
    mask_middle = (edge_zone_2 > 0) & (edge_zone_1 == 0)
    alpha_float[mask_middle] *= 0.6
    
    mask_inner = edge_zone_1 > 0
    alpha_float[mask_inner] *= 0.85
    
    # Save after transparency
    cv2.imwrite("debug_4_graduated.png", alpha_float.astype(np.uint8))
    
    print("4. Applying Gaussian blur...")
    alpha_smooth = cv2.GaussianBlur(alpha_float, (7, 7), 2.5)
    cv2.imwrite("debug_5_gaussian.png", alpha_smooth.astype(np.uint8))
    
    print("5. Special hair processing...")
    h, w = alpha.shape
    hair_region_height = int(h * 0.4)
    hair_alpha = cv2.GaussianBlur(alpha_float[:hair_region_height, :], (11, 11), 4.0)
    alpha_smooth[:hair_region_height, :] = hair_alpha
    cv2.imwrite("debug_6_hair.png", alpha_smooth.astype(np.uint8))
    
    print("6. Preserving subject...")
    alpha_smooth = np.maximum(alpha_smooth, original_alpha * 0.2)
    cv2.imwrite("debug_7_preserved.png", alpha_smooth.astype(np.uint8))
    
    print("7. Final bilateral filter...")
    alpha_final = cv2.bilateralFilter(alpha_smooth.astype(np.float32), 9, 75, 75)
    alpha_final = np.clip(alpha_final, 0, 255).astype(np.uint8)
    cv2.imwrite("debug_8_final_alpha.png", alpha_final)
    
    # Apply to image
    img_array[:,:,3] = alpha_final
    final_image = Image.fromarray(img_array)
    final_image.save("debug_9_final_result.png")
    
    # Create comparison
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    axes[0,0].imshow(alpha_before, cmap='gray')
    axes[0,0].set_title('Original Alpha')
    axes[0,0].axis('off')
    
    axes[0,1].imshow(edges, cmap='gray')
    axes[0,1].set_title('Detected Edges')
    axes[0,1].axis('off')
    
    axes[0,2].imshow(zones_viz, cmap='gray')
    axes[0,2].set_title('Edge Zones')
    axes[0,2].axis('off')
    
    axes[1,0].imshow(alpha_float.astype(np.uint8), cmap='gray')
    axes[1,0].set_title('After Graduated Transparency')
    axes[1,0].axis('off')
    
    axes[1,1].imshow(alpha_smooth.astype(np.uint8), cmap='gray')
    axes[1,1].set_title('After Smoothing')
    axes[1,1].axis('off')
    
    axes[1,2].imshow(alpha_final, cmap='gray')
    axes[1,2].set_title('Final Alpha')
    axes[1,2].axis('off')
    
    plt.tight_layout()
    plt.savefig('debug_processing_steps.png', dpi=150, bbox_inches='tight')
    
    print("\n✅ Debug files created:")
    print("  - debug_1_raw_removal.png - Initial removal")
    print("  - debug_2_edges.png - Edge detection")
    print("  - debug_3_zones.png - Edge zones")
    print("  - debug_4_graduated.png - After transparency")
    print("  - debug_5_gaussian.png - After Gaussian blur")
    print("  - debug_6_hair.png - After hair processing")
    print("  - debug_7_preserved.png - After preserving subject")
    print("  - debug_8_final_alpha.png - Final alpha channel")
    print("  - debug_9_final_result.png - Final result")
    print("  - debug_processing_steps.png - Visual comparison")
    
    # Compare edge pixels
    edge_before = np.sum((alpha_before > 10) & (alpha_before < 245))
    edge_after = np.sum((alpha_final > 10) & (alpha_final < 245))
    print(f"\nEdge pixels: {edge_before:,} → {edge_after:,}")

if __name__ == "__main__":
    debug_edge_processing("portrait.jpeg")