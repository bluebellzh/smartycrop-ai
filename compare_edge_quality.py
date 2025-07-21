#!/usr/bin/env python3
"""
Compare edge quality between different processing methods
"""

from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

def analyze_edge_quality(image_path, title):
    """Analyze and visualize edge quality"""
    img = Image.open(image_path)
    
    if img.mode != 'RGBA':
        print(f"⚠️ {image_path} is not RGBA")
        return None
        
    alpha = np.array(img)[:,:,3]
    
    # Calculate edge metrics
    edge_pixels = (alpha > 10) & (alpha < 245)
    edge_count = np.sum(edge_pixels)
    edge_percentage = (edge_count / alpha.size) * 100
    
    # Calculate smoothness (standard deviation of edge pixels)
    if edge_count > 0:
        edge_values = alpha[edge_pixels]
        edge_std = np.std(edge_values)
        edge_mean = np.mean(edge_values)
    else:
        edge_std = 0
        edge_mean = 0
    
    # Create edge visualization
    edge_viz = np.zeros_like(alpha)
    edge_viz[edge_pixels] = alpha[edge_pixels]
    
    print(f"\n{title}:")
    print(f"  Edge pixels: {edge_count:,} ({edge_percentage:.1f}%)")
    print(f"  Edge smoothness (std): {edge_std:.2f}")
    print(f"  Edge mean value: {edge_mean:.2f}")
    
    return {
        'alpha': alpha,
        'edge_viz': edge_viz,
        'edge_count': edge_count,
        'edge_percentage': edge_percentage,
        'edge_std': edge_std
    }

def main():
    """Compare different versions"""
    
    print("🔍 Edge Quality Comparison")
    print("=" * 50)
    
    # List of files to compare
    files = [
        ("portrait_current_method.png", "Basic Removal"),
        ("test_lite_enhanced.png", "Enhanced Lite Version"),
        ("test_enhanced_edges.png", "Full Enhanced Version")
    ]
    
    results = []
    for filepath, title in files:
        try:
            result = analyze_edge_quality(filepath, title)
            if result:
                results.append((title, result))
        except FileNotFoundError:
            print(f"⚠️ {filepath} not found")
    
    # Create comparison visualization
    if len(results) > 1:
        fig, axes = plt.subplots(len(results), 2, figsize=(10, 5*len(results)))
        
        for i, (title, data) in enumerate(results):
            # Alpha channel
            ax1 = axes[i, 0] if len(results) > 1 else axes[0]
            ax1.imshow(data['alpha'], cmap='gray')
            ax1.set_title(f"{title} - Alpha Channel")
            ax1.axis('off')
            
            # Edge visualization
            ax2 = axes[i, 1] if len(results) > 1 else axes[1]
            ax2.imshow(data['edge_viz'], cmap='hot')
            ax2.set_title(f"{title} - Edges ({data['edge_percentage']:.1f}%)")
            ax2.axis('off')
        
        plt.tight_layout()
        plt.savefig('edge_quality_comparison.png', dpi=150, bbox_inches='tight')
        print(f"\n✅ Comparison saved: edge_quality_comparison.png")
    
    print("\n📊 Summary:")
    print("-" * 50)
    for title, data in results:
        print(f"{title:30} | Edges: {data['edge_percentage']:5.1f}% | Smoothness: {data['edge_std']:6.2f}")

if __name__ == "__main__":
    main()