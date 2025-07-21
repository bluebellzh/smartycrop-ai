#!/usr/bin/env python3
"""
Test the correct way to use rembg with different models
"""

from rembg import remove, new_session
from PIL import Image
import numpy as np

def test_correct_usage():
    """Test the correct way to use different models with rembg"""
    
    img = Image.open("portrait.jpeg")
    
    print("Testing correct rembg usage...")
    print("=" * 60)
    
    # Create sessions for different models
    print("Creating model sessions...")
    session_u2net = new_session('u2net')
    session_human = new_session('u2net_human_seg')
    
    # Test 1: u2net without alpha matting
    print("\n1. u2net without alpha matting...")
    output1 = remove(img, session=session_u2net)
    output1.save("correct_u2net_no_matting.png")
    alpha1 = np.array(output1)[:,:,3]
    edge_pixels1 = np.sum((alpha1 > 0) & (alpha1 < 255))
    print(f"   Edge pixels: {edge_pixels1:,}")
    
    # Test 2: u2net_human_seg without alpha matting
    print("\n2. u2net_human_seg without alpha matting...")
    output2 = remove(img, session=session_human)
    output2.save("correct_human_no_matting.png")
    alpha2 = np.array(output2)[:,:,3]
    edge_pixels2 = np.sum((alpha2 > 0) & (alpha2 < 255))
    print(f"   Edge pixels: {edge_pixels2:,}")
    
    # Test 3: u2net_human_seg WITH alpha matting
    print("\n3. u2net_human_seg WITH alpha matting...")
    output3 = remove(
        img,
        session=session_human,
        alpha_matting=True,
        alpha_matting_foreground_threshold=270,
        alpha_matting_background_threshold=0,
        alpha_matting_erode_size=5
    )
    output3.save("correct_human_with_matting.png")
    alpha3 = np.array(output3)[:,:,3]
    edge_pixels3 = np.sum((alpha3 > 0) & (alpha3 < 255))
    print(f"   Edge pixels: {edge_pixels3:,}")
    
    print("\n" + "=" * 60)
    print("RESULTS:")
    print(f"u2net (no matting):              {edge_pixels1:,} edge pixels")
    print(f"u2net_human_seg (no matting):    {edge_pixels2:,} edge pixels")
    print(f"u2net_human_seg (WITH matting):  {edge_pixels3:,} edge pixels")
    
    # Check differences
    if edge_pixels2 != edge_pixels3:
        print("\n✅ Alpha matting IS working! Edge pixels changed.")
    else:
        print("\n⚠️  Alpha matting may not be having an effect.")
    
    # Compare quality
    if edge_pixels1 != edge_pixels2:
        print("✅ Different models produce different results.")
    else:
        print("⚠️  Models produce identical results.")

if __name__ == "__main__":
    test_correct_usage()