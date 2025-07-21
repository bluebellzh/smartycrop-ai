#!/usr/bin/env python3
"""
Verify if alpha matting is being applied by comparing outputs
"""

from rembg import remove
from PIL import Image
import numpy as np
import sys

def test_alpha_matting():
    """Test different configurations to see the difference"""
    
    # Load image
    img = Image.open("portrait.jpeg")
    
    print("Testing different background removal configurations...")
    print("=" * 60)
    
    # Test 1: Basic removal (no parameters)
    print("\n1. Basic removal (no parameters)...")
    output1 = remove(img)
    output1.save("test_basic_no_params.png")
    alpha1 = np.array(output1)[:,:,3]
    edge_pixels1 = np.sum((alpha1 > 0) & (alpha1 < 255))
    print(f"   Edge pixels: {edge_pixels1:,}")
    
    # Test 2: With u2net model (no alpha matting)
    print("\n2. With u2net model (no alpha matting)...")
    output2 = remove(img, model='u2net')
    output2.save("test_u2net_no_matting.png")
    alpha2 = np.array(output2)[:,:,3]
    edge_pixels2 = np.sum((alpha2 > 0) & (alpha2 < 255))
    print(f"   Edge pixels: {edge_pixels2:,}")
    
    # Test 3: With u2net_human_seg model (no alpha matting)
    print("\n3. With u2net_human_seg model (no alpha matting)...")
    output3 = remove(img, model='u2net_human_seg')
    output3.save("test_human_seg_no_matting.png")
    alpha3 = np.array(output3)[:,:,3]
    edge_pixels3 = np.sum((alpha3 > 0) & (alpha3 < 255))
    print(f"   Edge pixels: {edge_pixels3:,}")
    
    # Test 4: With u2net_human_seg and alpha matting
    print("\n4. With u2net_human_seg and alpha matting...")
    output4 = remove(
        img,
        model='u2net_human_seg',
        alpha_matting=True,
        alpha_matting_foreground_threshold=270,
        alpha_matting_background_threshold=0,
        alpha_matting_erode_size=5,
        alpha_matting_base_size=2000
    )
    output4.save("test_human_seg_with_matting.png")
    alpha4 = np.array(output4)[:,:,3]
    edge_pixels4 = np.sum((alpha4 > 0) & (alpha4 < 255))
    print(f"   Edge pixels: {edge_pixels4:,}")
    
    print("\n" + "=" * 60)
    print("COMPARISON:")
    print(f"Basic removal:              {edge_pixels1:,} edge pixels")
    print(f"u2net (no matting):         {edge_pixels2:,} edge pixels")
    print(f"u2net_human_seg (no mat):   {edge_pixels3:,} edge pixels")
    print(f"u2net_human_seg (WITH mat): {edge_pixels4:,} edge pixels")
    
    print("\n✅ Files created:")
    print("   - test_basic_no_params.png")
    print("   - test_u2net_no_matting.png")
    print("   - test_human_seg_no_matting.png")
    print("   - test_human_seg_with_matting.png")
    print("\nCompare these files to see the difference alpha matting makes!")
    
    # Check if the outputs are identical
    if np.array_equal(alpha1, alpha4):
        print("\n⚠️  WARNING: Basic and alpha matting outputs are IDENTICAL!")
        print("   This suggests alpha matting parameters may not be working.")
    else:
        print("\n✅ Outputs are different - alpha matting is having an effect!")

if __name__ == "__main__":
    test_alpha_matting()