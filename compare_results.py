#!/usr/bin/env python3
"""
Compare the portrait background removal results
"""

from PIL import Image
import numpy as np
from pathlib import Path

def compare_images():
    """Compare current vs improved results"""
    
    print("🔍 Comparing Background Removal Results")
    print("=" * 50)
    
    # Check if result files exist
    current_path = Path("portrait_current_method.png")
    improved_path = Path("portrait_improved_method.png")
    
    if not current_path.exists() or not improved_path.exists():
        print("❌ Result files not found. Run test_portrait_improvements.py first!")
        return
    
    # Load images
    current = Image.open(current_path)
    improved = Image.open(improved_path)
    
    print(f"\n📊 Image Comparison:")
    print(f"Current:  {current.size} {current.mode}")
    print(f"Improved: {improved.size} {improved.mode}")
    
    # Analyze alpha channels
    if current.mode == 'RGBA' and improved.mode == 'RGBA':
        current_alpha = np.array(current)[:,:,3]
        improved_alpha = np.array(improved)[:,:,3]
        
        # Calculate differences
        print(f"\n🎯 Alpha Channel Analysis:")
        
        # Transparency comparison
        current_transparent = np.sum(current_alpha == 0)
        improved_transparent = np.sum(improved_alpha == 0)
        print(f"Transparent pixels - Current: {current_transparent:,} | Improved: {improved_transparent:,}")
        
        # Edge pixel comparison (semi-transparent)
        current_edges = np.sum((current_alpha > 0) & (current_alpha < 255))
        improved_edges = np.sum((improved_alpha > 0) & (improved_alpha < 255))
        print(f"Edge pixels - Current: {current_edges:,} | Improved: {improved_edges:,}")
        
        # Calculate edge smoothness
        current_edge_std = np.std(current_alpha[(current_alpha > 0) & (current_alpha < 255)])
        improved_edge_std = np.std(improved_alpha[(improved_alpha > 0) & (improved_alpha < 255)])
        print(f"Edge smoothness (std) - Current: {current_edge_std:.2f} | Improved: {improved_edge_std:.2f}")
        
        # File sizes
        current_size = current_path.stat().st_size / 1024
        improved_size = improved_path.stat().st_size / 1024
        print(f"\n💾 File sizes:")
        print(f"Current:  {current_size:.1f} KB")
        print(f"Improved: {improved_size:.1f} KB")
        
        # Visual difference
        print(f"\n🎨 Visual Quality Indicators:")
        if improved_edges > current_edges * 0.5:
            print("✅ More gradual edge transitions (smoother)")
        if improved_edge_std > current_edge_std:
            print("✅ Higher edge variation (more natural)")
        if abs(improved_transparent - current_transparent) < current_transparent * 0.1:
            print("✅ Similar transparency coverage (consistent)")
    
    print(f"\n📁 Output files:")
    print(f"   • {current_path} - Current method")
    print(f"   • {improved_path} - Improved method")
    print(f"\n👀 Open both images to visually compare:")
    print(f"   - Look for smoother edges in the improved version")
    print(f"   - Check hair detail preservation")
    print(f"   - Notice transparency gradients")

if __name__ == "__main__":
    compare_images()