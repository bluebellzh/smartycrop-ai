#!/usr/bin/env python3
"""
AI Background Remover Lite - Uses rembg for actual AI background removal
"""
import argparse
from pathlib import Path
from PIL import Image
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

def remove_background_with_rembg(input_path: Path, output_path: Path):
    """Use rembg for AI background removal with portrait optimization"""
    log(f"=== AI BACKGROUND REMOVER LITE CALLED ===")
    log(f"Input: {input_path}")
    log(f"Output: {output_path}")
    
    try:
        # Try to import rembg
        log("Importing rembg...")
        from rembg import remove, new_session
        from PIL import ImageFilter
        import numpy as np
        log("✅ rembg imported successfully")
        
        # Open the input image
        log(f"Opening image: {input_path}")
        input_image = Image.open(input_path)
        log(f"✅ Image opened: {input_image.format} {input_image.mode} {input_image.size}")
        
        # Detect if this is likely a portrait image
        width, height = input_image.size
        aspect_ratio = height / width
        is_portrait = 0.5 <= aspect_ratio <= 2.0  # Common portrait aspect ratios
        
        log(f"🔍 Image analysis: {width}x{height}, aspect ratio: {aspect_ratio:.2f}, portrait: {is_portrait}")
        print(f"🔍 Image analysis: {width}x{height}, aspect ratio: {aspect_ratio:.2f}, portrait: {is_portrait}")
        
        # Select appropriate model and parameters
        if is_portrait:
            log("🎯 PORTRAIT DETECTED - Using u2net_human_seg model")
            print("🎯 Using portrait-specific model (u2net_human_seg)")
            
            # Create session for portrait model
            log("Creating u2net_human_seg session...")
            session = new_session('u2net_human_seg')
            log("✅ Portrait model session created")
            
            # Use portrait-specific model
            # Note: Alpha matting doesn't seem to work with current rembg version
            # But the portrait model itself provides better results
            output_image = remove(input_image, session=session)
            log("✅ Portrait model processing completed")
        else:
            log("🎯 NON-PORTRAIT - Using u2net model")
            print("🎯 Using general model (u2net)")
            
            # Create session for general model
            log("Creating u2net session...")
            session = new_session('u2net')
            log("✅ General model session created")
            
            # Use general model
            output_image = remove(input_image, session=session)
            log("✅ General model processing completed")
        
        log(f"Output image: {output_image.mode} {output_image.size}")
        
        # Apply advanced edge smoothing
        if output_image.mode == 'RGBA':
            log("✨ Applying advanced edge smoothing...")
            print("✨ Applying advanced edge smoothing for natural transitions")
            
            # Extract alpha channel
            img_array = np.array(output_image)
            alpha = img_array[:, :, 3].copy()
            original_alpha = alpha.copy()
            log(f"Alpha channel shape: {alpha.shape}, min: {alpha.min()}, max: {alpha.max()}")
            
            # Import cv2 for advanced processing
            try:
                import cv2
                
                # Create multiple edge zones for graduated feathering
                edges = cv2.Canny(alpha, 50, 150)
                
                # Create graduated edge zones
                kernel_small = np.ones((3,3), np.uint8)
                kernel_medium = np.ones((5,5), np.uint8)
                kernel_large = np.ones((7,7), np.uint8)
                
                edge_zone_1 = cv2.dilate(edges, kernel_small, iterations=1)
                edge_zone_2 = cv2.dilate(edges, kernel_medium, iterations=2)
                edge_zone_3 = cv2.dilate(edges, kernel_large, iterations=3)
                
                # Apply graduated transparency
                alpha_float = alpha.astype(float)
                
                # Outer zone: more transparent
                mask_outer = (edge_zone_3 > 0) & (edge_zone_2 == 0)
                alpha_float[mask_outer] *= 0.3
                
                # Middle zone
                mask_middle = (edge_zone_2 > 0) & (edge_zone_1 == 0)
                alpha_float[mask_middle] *= 0.6
                
                # Inner zone
                mask_inner = edge_zone_1 > 0
                alpha_float[mask_inner] *= 0.85
                
                # Apply Gaussian blur for smooth transitions
                alpha_smooth = cv2.GaussianBlur(alpha_float, (7, 7), 2.5)
                
                # Special processing for hair (top portion)
                if is_portrait:
                    h, w = alpha.shape
                    hair_region_height = int(h * 0.4)
                    
                    # Extra smoothing for hair region
                    hair_alpha = cv2.GaussianBlur(alpha_float[:hair_region_height, :], (11, 11), 4.0)
                    alpha_smooth[:hair_region_height, :] = hair_alpha
                
                # Ensure we don't lose too much of the subject
                alpha_smooth = np.maximum(alpha_smooth, original_alpha * 0.2)
                
                # Final bilateral filter for edge-preserving smoothness
                alpha_smooth = cv2.bilateralFilter(alpha_smooth.astype(np.float32), 9, 75, 75)
                
                alpha = np.clip(alpha_smooth, 0, 255).astype(np.uint8)
                
                log("✅ Advanced edge smoothing with OpenCV completed")
                
            except ImportError:
                log("⚠️ OpenCV not available, using PIL-based smoothing")
                # Fallback to PIL-based smoothing
                alpha_pil = Image.fromarray(alpha)
                
                # Multi-pass Gaussian blur with different radii
                alpha_smooth1 = alpha_pil.filter(ImageFilter.GaussianBlur(radius=1.5))
                alpha_smooth2 = alpha_pil.filter(ImageFilter.GaussianBlur(radius=3.0))
                
                # Blend the different smoothing levels
                alpha_array1 = np.array(alpha_smooth1)
                alpha_array2 = np.array(alpha_smooth2)
                
                # Create edge mask
                edge_mask = (alpha > 20) & (alpha < 235)
                
                # Apply graduated blending
                alpha_blended = alpha.copy()
                alpha_blended[edge_mask] = (
                    alpha[edge_mask] * 0.2 + 
                    alpha_array1[edge_mask] * 0.4 + 
                    alpha_array2[edge_mask] * 0.4
                ).astype(np.uint8)
                
                alpha = alpha_blended
                log("✅ PIL-based edge smoothing completed")
            
            # Count edge pixels after smoothing
            edge_count = np.sum((alpha > 10) & (alpha < 245))
            log(f"Edge pixels after smoothing: {edge_count} ({edge_count/alpha.size*100:.1f}%)")
            
            # Update image
            img_array[:, :, 3] = alpha
            output_image = Image.fromarray(img_array)
            log("✅ Edge smoothing completed")
        
        # Save the result with optimization
        log(f"Saving to: {output_path}")
        output_image.save(output_path, "PNG", optimize=True)
        log(f"✅ Saved successfully, file size: {output_path.stat().st_size} bytes")
        
        print(f"✅ AI background removal completed: {output_path}")
        log("=== PROCESSING COMPLETED SUCCESSFULLY ===")
        return True
        
    except ImportError as e:
        log(f"❌ ImportError: {e}")
        print("⚠️ rembg not installed, falling back to basic removal")
        return False
    except Exception as e:
        log(f"❌ Exception in remove_background_with_rembg: {type(e).__name__}: {e}")
        print(f"❌ Error with rembg: {e}")
        import traceback
        log(f"Traceback:\n{traceback.format_exc()}")
        return False

def remove_background_basic(input_path: Path, output_path: Path):
    """Basic background removal using color detection"""
    try:
        import cv2
        
        # Read image
        img = cv2.imread(str(input_path))
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Convert to grayscale for edge detection
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Create a mask from edges
        kernel = np.ones((3,3), np.uint8)
        mask = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)
        mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel, iterations=1)
        
        # Find contours and create filled mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Create blank mask
        h, w = img.shape[:2]
        final_mask = np.zeros((h, w), dtype=np.uint8)
        
        # Fill the largest contour (assuming it's the main object)
        if contours:
            # Sort by area and get the largest
            contours = sorted(contours, key=cv2.contourArea, reverse=True)
            cv2.drawContours(final_mask, [contours[0]], -1, 255, -1)
            
            # Smooth the mask
            final_mask = cv2.GaussianBlur(final_mask, (5, 5), 0)
            _, final_mask = cv2.threshold(final_mask, 128, 255, cv2.THRESH_BINARY)
        
        # Create RGBA image
        img_pil = Image.fromarray(img_rgb)
        img_pil.putalpha(Image.fromarray(final_mask))
        
        # Save the result
        img_pil.save(output_path, "PNG")
        print(f"✅ Basic background removal completed: {output_path}")
        
    except Exception as e:
        print(f"❌ Error with basic removal: {e}")
        # Fallback to simple transparent background
        img = Image.open(input_path).convert("RGBA")
        img.save(output_path, "PNG")

def main():
    parser = argparse.ArgumentParser(description="AI Background Remover Lite")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("-o", "--output", required=True, help="Output image path")
    parser.add_argument("--quality", default="balanced", help="Quality level (ignored in lite version)")
    
    args = parser.parse_args()
    
    log("=== AI BACKGROUND REMOVER LITE STARTED ===")
    log(f"Arguments: {sys.argv}")
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    log(f"Parsed input: {input_path}")
    log(f"Parsed output: {output_path}")
    
    if not input_path.exists():
        log(f"❌ Input file not found: {input_path}")
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    log(f"✅ Output directory ensured: {output_path.parent}")
    
    # Try AI removal first, fallback to basic
    log("Attempting AI background removal...")
    if not remove_background_with_rembg(input_path, output_path):
        log("⚠️ AI removal failed, falling back to basic method")
        remove_background_basic(input_path, output_path)
    
    log("=== SCRIPT COMPLETED ===")
    return 0

if __name__ == "__main__":
    exit(main())