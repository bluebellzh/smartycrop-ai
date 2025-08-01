#!/usr/bin/env python3
"""
Analyze and visualize the differences between extraction methods
"""
import numpy as np
from PIL import Image
import cv2
import os
import matplotlib.pyplot as plt

def analyze_studio_results():
    """Analyze the extraction quality differences"""
    
    # Load the three results
    basic = Image.open("studio_portrait_output/1_basic.png")
    standard = Image.open("studio_portrait_output/2_standard.png")
    studio = Image.open("studio_portrait_output/3_studio.png")
    
    # Convert to numpy arrays
    basic_np = np.array(basic)
    standard_np = np.array(standard)
    studio_np = np.array(studio)
    
    # Extract alpha channels
    alpha_basic = basic_np[:, :, 3]
    alpha_standard = standard_np[:, :, 3]
    alpha_studio = studio_np[:, :, 3]
    
    # Create analysis directory
    os.makedirs("studio_portrait_output/analysis", exist_ok=True)
    
    # 1. Alpha channel comparison
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    axes[0].imshow(alpha_basic, cmap='gray')
    axes[0].set_title('Basic Alpha')
    axes[0].axis('off')
    
    axes[1].imshow(alpha_standard, cmap='gray')
    axes[1].set_title('Standard Alpha')
    axes[1].axis('off')
    
    axes[2].imshow(alpha_studio, cmap='gray')
    axes[2].set_title('Studio Alpha')
    axes[2].axis('off')
    
    plt.tight_layout()
    plt.savefig("studio_portrait_output/analysis/alpha_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    # 2. Edge quality comparison
    # Detect edges in each alpha channel
    edges_basic = cv2.Canny(alpha_basic, 50, 150)
    edges_standard = cv2.Canny(alpha_standard, 50, 150)
    edges_studio = cv2.Canny(alpha_studio, 50, 150)
    
    # Create colored edge comparison
    edge_comparison = np.zeros((alpha_basic.shape[0], alpha_basic.shape[1], 3), dtype=np.uint8)
    edge_comparison[:, :, 0] = edges_basic  # Red for basic
    edge_comparison[:, :, 1] = edges_standard  # Green for standard
    edge_comparison[:, :, 2] = edges_studio  # Blue for studio
    
    Image.fromarray(edge_comparison).save(
        "studio_portrait_output/analysis/edge_comparison.png"
    )
    
    # 3. Face region detail comparison
    # Focus on face area (central region)
    h, w = alpha_basic.shape
    face_y1, face_y2 = int(h * 0.2), int(h * 0.7)
    face_x1, face_x2 = int(w * 0.3), int(w * 0.7)
    
    face_basic = basic_np[face_y1:face_y2, face_x1:face_x2]
    face_standard = standard_np[face_y1:face_y2, face_x1:face_x2]
    face_studio = studio_np[face_y1:face_y2, face_x1:face_x2]
    
    # Create side-by-side face comparison
    face_comparison = np.hstack([
        face_basic,
        np.ones((face_basic.shape[0], 20, 4), dtype=np.uint8) * 128,
        face_standard,
        np.ones((face_basic.shape[0], 20, 4), dtype=np.uint8) * 128,
        face_studio
    ])
    
    Image.fromarray(face_comparison).save(
        "studio_portrait_output/analysis/face_detail_comparison.png"
    )
    
    # 4. Hair region detail comparison
    # Focus on hair area (top region)
    hair_y1, hair_y2 = 0, int(h * 0.4)
    hair_x1, hair_x2 = int(w * 0.2), int(w * 0.8)
    
    hair_basic = basic_np[hair_y1:hair_y2, hair_x1:hair_x2]
    hair_standard = standard_np[hair_y1:hair_y2, hair_x1:hair_x2]
    hair_studio = studio_np[hair_y1:hair_y2, hair_x1:hair_x2]
    
    # Create side-by-side hair comparison
    hair_comparison = np.hstack([
        hair_basic,
        np.ones((hair_basic.shape[0], 20, 4), dtype=np.uint8) * 128,
        hair_standard,
        np.ones((hair_basic.shape[0], 20, 4), dtype=np.uint8) * 128,
        hair_studio
    ])
    
    Image.fromarray(hair_comparison).save(
        "studio_portrait_output/analysis/hair_detail_comparison.png"
    )
    
    # 5. Quality metrics
    print("\n📊 Quality Metrics Analysis:")
    print("=" * 50)
    
    for name, alpha in [("Basic", alpha_basic), ("Standard", alpha_standard), ("Studio", alpha_studio)]:
        # Edge smoothness
        edges = cv2.Canny(alpha, 50, 150)
        edge_pixels = np.sum(edges > 0)
        
        # Semi-transparent pixels (good for anti-aliasing)
        semi_transparent = np.sum((alpha > 10) & (alpha < 245))
        
        # Coverage
        coverage = np.sum(alpha > 10) / alpha.size
        
        # Gradient smoothness
        grad_x = np.abs(np.diff(alpha.astype(float), axis=1))
        grad_y = np.abs(np.diff(alpha.astype(float), axis=0))
        avg_gradient = (np.mean(grad_x[grad_x > 0]) + np.mean(grad_y[grad_y > 0])) / 2
        
        print(f"\n{name} Mode:")
        print(f"  Edge pixels: {edge_pixels:,}")
        print(f"  Semi-transparent pixels: {semi_transparent:,} ({semi_transparent/alpha.size*100:.1f}%)")
        print(f"  Coverage: {coverage*100:.1f}%")
        print(f"  Average gradient: {avg_gradient:.2f} (lower = smoother)")
        
        # Face region preservation check
        face_alpha = alpha[face_y1:face_y2, face_x1:face_x2]
        face_coverage = np.sum(face_alpha > 100) / face_alpha.size
        print(f"  Face region coverage: {face_coverage*100:.1f}%")
    
    print("\n✅ Analysis complete!")
    print(f"\n📁 Detailed visualizations saved in: studio_portrait_output/analysis/")
    print("  • alpha_comparison.png - Alpha channel comparison")
    print("  • edge_comparison.png - Edge quality (R=basic, G=standard, B=studio)")
    print("  • face_detail_comparison.png - Face region detail")
    print("  • hair_detail_comparison.png - Hair region detail")

if __name__ == "__main__":
    analyze_studio_results()