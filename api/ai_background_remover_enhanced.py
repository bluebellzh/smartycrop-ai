#!/usr/bin/env python3
"""
Enhanced AI Background Remover with Advanced Edge Processing
"""
import argparse
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps
import numpy as np
import cv2
import sys
from datetime import datetime

# Enable detailed logging
DEBUG = True

def log(message):
    """Log with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    print(f"[{timestamp}] {message}", file=sys.stderr)
    sys.stderr.flush()

def advanced_edge_processing(image_rgba, is_portrait=True):
    """Apply advanced edge processing for natural-looking cutouts"""
    log("Starting advanced edge processing...")
    
    # Convert to numpy array
    img_array = np.array(image_rgba)
    alpha = img_array[:,:,3].copy()
    
    # 1. Initial edge detection
    edges = cv2.Canny(alpha, 50, 150)
    
    # 2. Create edge zones for graduated processing
    # Zone 1: Hard edge (will be softened)
    kernel_small = np.ones((3,3), np.uint8)
    edge_zone_1 = cv2.dilate(edges, kernel_small, iterations=1)
    
    # Zone 2: Transition zone
    kernel_medium = np.ones((5,5), np.uint8)
    edge_zone_2 = cv2.dilate(edges, kernel_medium, iterations=2)
    
    # Zone 3: Feather zone
    kernel_large = np.ones((7,7), np.uint8)
    edge_zone_3 = cv2.dilate(edges, kernel_large, iterations=3)
    
    log(f"Edge zones created - Zone1: {np.sum(edge_zone_1>0)}, Zone2: {np.sum(edge_zone_2>0)}, Zone3: {np.sum(edge_zone_3>0)}")
    
    # 3. Create smooth gradient alpha
    alpha_smooth = alpha.copy().astype(float)
    
    # Apply graduated transparency
    # Zone 3 (outermost): 0-30% opacity
    mask_zone_3 = (edge_zone_3 > 0) & (edge_zone_2 == 0)
    alpha_smooth[mask_zone_3] = alpha_smooth[mask_zone_3] * 0.3
    
    # Zone 2 (middle): 30-70% opacity  
    mask_zone_2 = (edge_zone_2 > 0) & (edge_zone_1 == 0)
    alpha_smooth[mask_zone_2] = alpha_smooth[mask_zone_2] * 0.5
    
    # Zone 1 (inner): 70-90% opacity
    mask_zone_1 = edge_zone_1 > 0
    alpha_smooth[mask_zone_1] = alpha_smooth[mask_zone_1] * 0.8
    
    # 4. Apply Gaussian blur for natural feathering
    alpha_smooth = cv2.GaussianBlur(alpha_smooth, (5, 5), 2.0)
    
    # 5. Special hair processing for portraits
    if is_portrait:
        log("Applying special hair edge processing...")
        
        # Detect potential hair regions (top part of image)
        h, w = alpha.shape
        hair_region = alpha[:int(h*0.4), :]  # Top 40% of image
        
        # Create hair mask with more aggressive feathering
        hair_edges = cv2.Canny(hair_region, 30, 100)
        hair_dilated = cv2.dilate(hair_edges, kernel_large, iterations=4)
        
        # Apply stronger blur to hair regions
        hair_mask = np.zeros_like(alpha)
        hair_mask[:int(h*0.4), :] = hair_dilated
        
        # Blend with extra smoothing for hair
        hair_alpha = cv2.GaussianBlur(alpha.astype(float), (9, 9), 3.0)
        alpha_smooth = np.where(hair_mask > 0, hair_alpha, alpha_smooth)
    
    # 6. Final smoothing pass
    alpha_smooth = cv2.bilateralFilter(alpha_smooth.astype(np.float32), 9, 75, 75)
    
    # 7. Ensure valid alpha range
    alpha_smooth = np.clip(alpha_smooth, 0, 255).astype(np.uint8)
    
    # Update the image
    img_array[:,:,3] = alpha_smooth
    
    log("Advanced edge processing completed")
    return Image.fromarray(img_array)

def remove_background_enhanced(input_path: Path, output_path: Path):
    """Enhanced background removal with better edge processing"""
    log(f"=== ENHANCED AI BACKGROUND REMOVER ===")
    log(f"Input: {input_path}")
    log(f"Output: {output_path}")
    
    try:
        # Import rembg
        log("Importing rembg...")
        from rembg import remove, new_session
        log("✅ rembg imported successfully")
        
        # Open image
        log(f"Opening image: {input_path}")
        input_image = Image.open(input_path)
        log(f"✅ Image opened: {input_image.format} {input_image.mode} {input_image.size}")
        
        # Detect if portrait
        width, height = input_image.size
        aspect_ratio = height / width
        is_portrait = 0.5 <= aspect_ratio <= 2.0
        
        log(f"🔍 Image analysis: {width}x{height}, aspect ratio: {aspect_ratio:.2f}, portrait: {is_portrait}")
        
        # Select appropriate model
        if is_portrait:
            log("🎯 PORTRAIT DETECTED - Using u2net_human_seg model")
            session = new_session('u2net_human_seg')
        else:
            log("🎯 NON-PORTRAIT - Using u2net model")
            session = new_session('u2net')
        
        # Remove background
        log("Removing background...")
        output_image = remove(input_image, session=session)
        log("✅ Initial background removal completed")
        
        # Apply advanced edge processing
        log("Applying enhanced edge processing...")
        output_image = advanced_edge_processing(output_image, is_portrait)
        
        # Additional refinement using PIL filters
        log("Applying final refinements...")
        
        # Extract alpha channel for processing
        if output_image.mode == 'RGBA':
            r, g, b, a = output_image.split()
            
            # Apply slight blur to alpha for smoother edges
            a_blurred = a.filter(ImageFilter.GaussianBlur(radius=1))
            
            # Enhance edge smoothness with custom kernel
            edge_enhance_kernel = ImageFilter.Kernel(
                size=(5, 5),
                kernel=[
                    0, 1, 1, 1, 0,
                    1, 2, 4, 2, 1,
                    1, 4, 8, 4, 1,
                    1, 2, 4, 2, 1,
                    0, 1, 1, 1, 0
                ],
                scale=32,
                offset=0
            )
            a_enhanced = a_blurred.filter(edge_enhance_kernel)
            
            # Recombine channels
            output_image = Image.merge('RGBA', (r, g, b, a_enhanced))
        
        # Save with optimization
        log(f"Saving to: {output_path}")
        output_image.save(output_path, "PNG", optimize=True)
        log(f"✅ Saved successfully, file size: {output_path.stat().st_size} bytes")
        
        print(f"✅ Enhanced AI background removal completed: {output_path}")
        log("=== PROCESSING COMPLETED SUCCESSFULLY ===")
        return True
        
    except Exception as e:
        log(f"❌ Exception: {type(e).__name__}: {e}")
        print(f"❌ Error: {e}")
        import traceback
        log(f"Traceback:\n{traceback.format_exc()}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Enhanced AI Background Remover")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("-o", "--output", required=True, help="Output image path")
    
    args = parser.parse_args()
    
    log("=== ENHANCED AI BACKGROUND REMOVER STARTED ===")
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        log(f"❌ Input file not found: {input_path}")
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Process image
    success = remove_background_enhanced(input_path, output_path)
    
    log("=== SCRIPT COMPLETED ===")
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())