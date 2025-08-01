#!/usr/bin/env python3
"""
Visualize the differences between basic and enhanced portrait extraction
"""
import numpy as np
from PIL import Image
import cv2
import os

def create_detailed_comparison():
    """Create detailed comparison visualizations"""
    
    basic = Image.open("test_portrait_output/portrait_basic.png")
    enhanced = Image.open("test_portrait_output/portrait_enhanced.png")
    
    # Convert to numpy arrays
    basic_np = np.array(basic)
    enhanced_np = np.array(enhanced)
    
    # Extract alpha channels
    alpha_basic = basic_np[:, :, 3]
    alpha_enhanced = enhanced_np[:, :, 3]
    
    # Create difference map
    alpha_diff = np.abs(alpha_enhanced.astype(float) - alpha_basic.astype(float))
    
    # Create visualizations
    output_dir = "test_portrait_output/analysis"
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Alpha channel visualization
    Image.fromarray(alpha_basic).save(os.path.join(output_dir, "alpha_basic.png"))
    Image.fromarray(alpha_enhanced).save(os.path.join(output_dir, "alpha_enhanced.png"))
    
    # 2. Difference heatmap
    # Normalize and colorize the difference
    alpha_diff_norm = (alpha_diff / alpha_diff.max() * 255).astype(np.uint8)
    heatmap = cv2.applyColorMap(alpha_diff_norm, cv2.COLORMAP_JET)
    Image.fromarray(cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)).save(
        os.path.join(output_dir, "difference_heatmap.png")
    )
    
    # 3. Edge detection comparison
    edges_basic = cv2.Canny(alpha_basic, 50, 150)
    edges_enhanced = cv2.Canny(alpha_enhanced, 50, 150)
    
    # Combine edges for visualization
    edge_comparison = np.zeros((alpha_basic.shape[0], alpha_basic.shape[1], 3), dtype=np.uint8)
    edge_comparison[:, :, 0] = edges_basic  # Red for basic
    edge_comparison[:, :, 1] = edges_enhanced  # Green for enhanced
    edge_comparison[:, :, 2] = edges_basic & edges_enhanced  # Blue for common
    
    Image.fromarray(edge_comparison).save(
        os.path.join(output_dir, "edge_comparison.png")
    )
    
    # 4. Create a zoomed comparison of hair region
    # Focus on top portion where hair is likely to be
    hair_region_y1 = 50
    hair_region_y2 = 400
    hair_region_x1 = 200
    hair_region_x2 = 600
    
    hair_basic = basic_np[hair_region_y1:hair_region_y2, hair_region_x1:hair_region_x2]
    hair_enhanced = enhanced_np[hair_region_y1:hair_region_y2, hair_region_x1:hair_region_x2]
    
    # Create side-by-side zoomed comparison
    hair_comparison = np.hstack([hair_basic, np.ones((hair_basic.shape[0], 20, 4), dtype=np.uint8) * 200, hair_enhanced])
    Image.fromarray(hair_comparison).save(
        os.path.join(output_dir, "hair_region_comparison.png")
    )
    
    # 5. Semi-transparent pixel distribution
    # Create histogram of alpha values
    hist_basic, _ = np.histogram(alpha_basic[alpha_basic > 0], bins=256, range=(0, 256))
    hist_enhanced, _ = np.histogram(alpha_enhanced[alpha_enhanced > 0], bins=256, range=(0, 256))
    
    # Focus on semi-transparent range (10-245)
    semi_range = range(10, 246)
    semi_basic = sum(hist_basic[i] for i in semi_range)
    semi_enhanced = sum(hist_enhanced[i] for i in semi_range)
    
    print("\nDetailed Analysis:")
    print(f"Semi-transparent pixels in hair region:")
    print(f"  Basic: {semi_basic:,}")
    print(f"  Enhanced: {semi_enhanced:,} ({(semi_enhanced/semi_basic - 1)*100:+.1f}%)")
    
    # Calculate edge smoothness in hair region
    hair_alpha_basic = alpha_basic[hair_region_y1:hair_region_y2, hair_region_x1:hair_region_x2]
    hair_alpha_enhanced = alpha_enhanced[hair_region_y1:hair_region_y2, hair_region_x1:hair_region_x2]
    
    # Gradient analysis
    grad_basic = np.gradient(hair_alpha_basic.astype(float))
    grad_enhanced = np.gradient(hair_alpha_enhanced.astype(float))
    
    grad_mag_basic = np.sqrt(grad_basic[0]**2 + grad_basic[1]**2)
    grad_mag_enhanced = np.sqrt(grad_enhanced[0]**2 + grad_enhanced[1]**2)
    
    print(f"\nHair region gradient analysis:")
    print(f"  Basic: mean={np.mean(grad_mag_basic):.2f}, std={np.std(grad_mag_basic):.2f}")
    print(f"  Enhanced: mean={np.mean(grad_mag_enhanced):.2f}, std={np.std(grad_mag_enhanced):.2f}")
    
    print(f"\n✅ Analysis complete! Check {output_dir}/ for visualizations:")
    print("  - alpha_basic.png / alpha_enhanced.png: Alpha channels")
    print("  - difference_heatmap.png: Where the differences are (red = more difference)")
    print("  - edge_comparison.png: Edge detection (red=basic only, green=enhanced only, blue=both)")
    print("  - hair_region_comparison.png: Zoomed view of hair area")

if __name__ == "__main__":
    create_detailed_comparison()