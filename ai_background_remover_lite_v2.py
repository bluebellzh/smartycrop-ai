#!/usr/bin/env python3
"""
AI Background Remover Lite V2 - With MORE aggressive edge smoothing
"""
import argparse
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
import sys
from datetime import datetime

# Enable detailed logging
DEBUG = True

def log(message):
    """Log with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    print(f"[{timestamp}] {message}", file=sys.stderr)
    sys.stderr.flush()

def aggressive_edge_smoothing(image_rgba, is_portrait=True):
    """Apply VERY aggressive edge smoothing for natural cutouts"""
    log("Applying AGGRESSIVE edge smoothing...")
    
    img_array = np.array(image_rgba)
    alpha = img_array[:,:,3].copy()
    
    try:
        import cv2
        
        # More aggressive edge detection
        edges = cv2.Canny(alpha, 30, 80)  # Lower thresholds
        
        # Larger kernels for more feathering
        kernel_small = np.ones((5,5), np.uint8)
        kernel_medium = np.ones((9,9), np.uint8)
        kernel_large = np.ones((13,13), np.uint8)
        kernel_xlarge = np.ones((17,17), np.uint8)
        
        # Create more zones
        edge_zone_1 = cv2.dilate(edges, kernel_small, iterations=2)
        edge_zone_2 = cv2.dilate(edges, kernel_medium, iterations=3)
        edge_zone_3 = cv2.dilate(edges, kernel_large, iterations=4)
        edge_zone_4 = cv2.dilate(edges, kernel_xlarge, iterations=5)
        
        alpha_float = alpha.astype(float)
        
        # More aggressive transparency graduation
        mask_outer = (edge_zone_4 > 0) & (edge_zone_3 == 0)
        alpha_float[mask_outer] *= 0.1  # Very transparent
        
        mask_mid_outer = (edge_zone_3 > 0) & (edge_zone_2 == 0)
        alpha_float[mask_mid_outer] *= 0.3
        
        mask_mid_inner = (edge_zone_2 > 0) & (edge_zone_1 == 0)
        alpha_float[mask_mid_inner] *= 0.5
        
        mask_inner = edge_zone_1 > 0
        alpha_float[mask_inner] *= 0.7
        
        # Multiple blur passes
        alpha_smooth = cv2.GaussianBlur(alpha_float, (11, 11), 4.0)
        alpha_smooth = cv2.GaussianBlur(alpha_smooth, (9, 9), 3.0)
        
        # Extra aggressive hair smoothing
        if is_portrait:
            h, w = alpha.shape
            # Process top 50% for hair
            hair_region_height = int(h * 0.5)
            hair_alpha = cv2.GaussianBlur(alpha_float[:hair_region_height, :], (15, 15), 5.0)
            alpha_smooth[:hair_region_height, :] = hair_alpha
        
        # Strong bilateral filter
        alpha_smooth = cv2.bilateralFilter(alpha_smooth.astype(np.float32), 15, 100, 100)
        
        # Don't preserve too much of original - we want smooth edges
        alpha_smooth = np.maximum(alpha_smooth, alpha.astype(float) * 0.1)
        
        alpha = np.clip(alpha_smooth, 0, 255).astype(np.uint8)
        
        log("✅ AGGRESSIVE edge smoothing completed")
        
    except ImportError:
        log("Using PIL-based AGGRESSIVE smoothing")
        # Aggressive PIL fallback
        alpha_pil = Image.fromarray(alpha)
        
        # Multiple heavy blurs
        for radius in [2, 3, 4, 5]:
            alpha_pil = alpha_pil.filter(ImageFilter.GaussianBlur(radius=radius))
        
        alpha = np.array(alpha_pil)
    
    # Update image
    img_array[:,:,3] = alpha
    return Image.fromarray(img_array)

def remove_background_with_rembg(input_path: Path, output_path: Path):
    """Use rembg for AI background removal with AGGRESSIVE smoothing"""
    log(f"=== AI BACKGROUND REMOVER LITE V2 ===")
    log(f"Input: {input_path}")
    log(f"Output: {output_path}")
    
    try:
        from rembg import remove, new_session
        
        # Open image
        input_image = Image.open(input_path)
        width, height = input_image.size
        aspect_ratio = height / width
        is_portrait = 0.5 <= aspect_ratio <= 2.0
        
        log(f"🔍 Image: {width}x{height}, portrait: {is_portrait}")
        print(f"🔍 Image analysis: {width}x{height}, aspect ratio: {aspect_ratio:.2f}, portrait: {is_portrait}")
        
        # Select model
        if is_portrait:
            log("🎯 Using u2net_human_seg model")
            print("🎯 Using portrait-specific model (u2net_human_seg)")
            session = new_session('u2net_human_seg')
        else:
            log("🎯 Using u2net model")
            print("🎯 Using general model (u2net)")
            session = new_session('u2net')
        
        # Remove background
        output_image = remove(input_image, session=session)
        
        # Apply AGGRESSIVE edge smoothing
        print("✨ Applying AGGRESSIVE edge smoothing for ultra-smooth transitions")
        output_image = aggressive_edge_smoothing(output_image, is_portrait)
        
        # Save
        output_image.save(output_path, "PNG", optimize=True)
        print(f"✅ AI background removal completed: {output_path}")
        
        return True
        
    except Exception as e:
        log(f"❌ Error: {e}")
        print(f"❌ Error: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="AI Background Remover Lite V2")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("-o", "--output", required=True, help="Output image path")
    parser.add_argument("--quality", default="balanced", help="Quality level (ignored)")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not remove_background_with_rembg(input_path, output_path):
        print("Failed to process image")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())