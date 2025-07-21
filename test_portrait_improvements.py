#!/usr/bin/env python3
"""
Test script to compare portrait background removal quality

This script demonstrates the difference between:
1. Current implementation (general model, no alpha matting)
2. Improved implementation (portrait model, alpha matting, edge smoothing)
"""

import io
import sys
from pathlib import Path
from PIL import Image
import numpy as np

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_current_implementation(image_path: str) -> Image.Image:
    """Test with current implementation (general model, no enhancements)"""
    from rembg import remove
    
    print("Testing CURRENT implementation:")
    print("- Model: u2net (general)")
    print("- Alpha matting: DISABLED")
    print("- Edge smoothing: NONE")
    
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Current implementation - basic remove
    output = remove(image_data)
    
    return Image.open(io.BytesIO(output))


def test_improved_implementation(image_path: str) -> Image.Image:
    """Test with improved implementation (portrait model, alpha matting, edge smoothing)"""
    from rembg import remove
    
    print("\nTesting IMPROVED implementation:")
    print("- Model: u2net_human_seg (portrait-specific)")
    print("- Alpha matting: ENABLED")
    print("- Edge smoothing: APPLIED")
    
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Improved implementation with portrait model and alpha matting
    output = remove(
        image_data,
        model='u2net_human_seg',  # Portrait-specific model
        alpha_matting=True,
        alpha_matting_foreground_threshold=270,
        alpha_matting_background_threshold=0,
        alpha_matting_erode_size=5,
        alpha_matting_base_size=2000
    )
    
    # Apply edge smoothing
    img = Image.open(io.BytesIO(output))
    img = smooth_portrait_edges(img)
    
    return img


def smooth_portrait_edges(img: Image.Image) -> Image.Image:
    """Apply edge smoothing for better hair and detail rendering"""
    from PIL import ImageFilter
    
    if img.mode != "RGBA":
        return img
    
    # Convert to numpy array
    img_array = np.array(img)
    alpha = img_array[:, :, 3]
    
    # Create smoothed alpha
    alpha_pil = Image.fromarray(alpha)
    alpha_smooth = alpha_pil.filter(ImageFilter.GaussianBlur(radius=1))
    alpha_smooth_array = np.array(alpha_smooth)
    
    # Find edge pixels (semi-transparent areas)
    edge_mask = (alpha > 10) & (alpha < 245)
    
    # Apply smoothing only to edges
    alpha[edge_mask] = alpha_smooth_array[edge_mask]
    
    # Update image
    img_array[:, :, 3] = alpha
    
    return Image.fromarray(img_array)


def analyze_quality(img: Image.Image, name: str):
    """Analyze the quality of background removal"""
    if img.mode != "RGBA":
        print(f"\n{name} - No transparency!")
        return
    
    # Get alpha channel
    alpha = np.array(img)[:, :, 3]
    
    # Calculate metrics
    transparent_pixels = np.sum(alpha == 0)
    opaque_pixels = np.sum(alpha == 255)
    edge_pixels = np.sum((alpha > 0) & (alpha < 255))
    total_pixels = alpha.size
    
    transparency_ratio = transparent_pixels / total_pixels
    edge_ratio = edge_pixels / total_pixels
    
    print(f"\n{name} Quality Metrics:")
    print(f"- Transparency ratio: {transparency_ratio:.2%}")
    print(f"- Edge pixel ratio: {edge_ratio:.2%} (smooth edges)")
    print(f"- Clean cutout ratio: {opaque_pixels / total_pixels:.2%}")
    
    # Edge quality assessment
    if edge_ratio > 0.05:
        print("- Edge quality: POOR (too many rough edges)")
    elif edge_ratio > 0.02:
        print("- Edge quality: GOOD (smooth transitions)")
    else:
        print("- Edge quality: EXCELLENT (clean edges)")


def main():
    """Compare portrait background removal quality"""
    
    # Check if image path was provided
    if len(sys.argv) < 2:
        print("Usage: python test_portrait_improvements.py <portrait_image_path>")
        print("\nExample: python test_portrait_improvements.py portrait.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    if not Path(image_path).exists():
        print(f"Error: Image file '{image_path}' not found!")
        sys.exit(1)
    
    print(f"Processing portrait: {image_path}")
    print("=" * 60)
    
    # Test current implementation
    try:
        current_result = test_current_implementation(image_path)
        current_result.save("portrait_current_method.png")
        print("\nSaved: portrait_current_method.png")
        analyze_quality(current_result, "CURRENT Method")
    except Exception as e:
        print(f"Current implementation failed: {e}")
    
    print("\n" + "-" * 60)
    
    # Test improved implementation
    try:
        improved_result = test_improved_implementation(image_path)
        improved_result.save("portrait_improved_method.png")
        print("\nSaved: portrait_improved_method.png")
        analyze_quality(improved_result, "IMPROVED Method")
    except Exception as e:
        print(f"Improved implementation failed: {e}")
    
    print("\n" + "=" * 60)
    print("\nComparison complete!")
    print("Check the output files:")
    print("- portrait_current_method.png (current quality)")
    print("- portrait_improved_method.png (improved quality)")
    print("\nThe improved method should show:")
    print("✓ Better hair detail preservation")
    print("✓ Smoother edges around the subject")
    print("✓ More accurate boundary detection")
    print("✓ Less artifacts in complex areas")


if __name__ == "__main__":
    main()