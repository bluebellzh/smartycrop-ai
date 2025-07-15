#!/usr/bin/env python3
"""
AI Background Remover Lite - Uses rembg for actual AI background removal
"""
import argparse
from pathlib import Path
from PIL import Image
import numpy as np

def remove_background_with_rembg(input_path: Path, output_path: Path):
    """Use rembg for AI background removal"""
    try:
        # Try to import rembg
        from rembg import remove
        
        # Open the input image
        input_image = Image.open(input_path)
        
        # Remove background using rembg
        output_image = remove(input_image)
        
        # Save the result
        output_image.save(output_path, "PNG")
        
        print(f"✅ AI background removal completed: {output_path}")
        return True
        
    except ImportError:
        print("⚠️ rembg not installed, falling back to basic removal")
        return False
    except Exception as e:
        print(f"❌ Error with rembg: {e}")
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
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Try AI removal first, fallback to basic
    if not remove_background_with_rembg(input_path, output_path):
        remove_background_basic(input_path, output_path)
    
    return 0

if __name__ == "__main__":
    exit(main())