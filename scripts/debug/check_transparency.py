#!/usr/bin/env python3
"""Check transparency of extracted icons"""

from PIL import Image
import numpy as np
from pathlib import Path

def check_transparency(icon_dir):
    print("🔍 Checking Icon Transparency")
    print("=" * 50)
    
    icons_path = Path(icon_dir)
    icon_files = sorted(icons_path.glob("*.png"))[:5]  # Check first 5 icons
    
    for icon_file in icon_files:
        img = Image.open(icon_file)
        img_array = np.array(img)
        
        if img_array.shape[2] == 4:  # Has alpha channel
            alpha = img_array[:,:,3]
            transparent_pixels = np.sum(alpha == 0)
            semi_transparent = np.sum((alpha > 0) & (alpha < 255))
            opaque_pixels = np.sum(alpha == 255)
            total_pixels = alpha.size
            
            transparency_ratio = (transparent_pixels / total_pixels) * 100
            
            print(f"\n📄 {icon_file.name}")
            print(f"   Size: {img.size}")
            print(f"   Transparent pixels: {transparent_pixels:,} ({transparency_ratio:.1f}%)")
            print(f"   Semi-transparent: {semi_transparent:,}")
            print(f"   Opaque pixels: {opaque_pixels:,}")
            
            # Check corners for transparency
            corners = [
                alpha[0, 0], alpha[0, -1],
                alpha[-1, 0], alpha[-1, -1]
            ]
            corner_transparent = sum(1 for c in corners if c == 0)
            print(f"   Transparent corners: {corner_transparent}/4")
            
            # Check if background is properly removed
            if transparency_ratio > 30:
                print(f"   ✅ Good transparency - background removed")
            elif transparency_ratio > 10:
                print(f"   ⚠️  Some transparency - partial background removal")
            else:
                print(f"   ❌ Low transparency - background may not be removed")

if __name__ == "__main__":
    import sys
    icon_dir = sys.argv[1] if len(sys.argv) > 1 else "test_bg_removal/icons"
    check_transparency(icon_dir)