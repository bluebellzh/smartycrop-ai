#!/usr/bin/env python3
"""
Blur Background Processor
Implements proper blur background effect for portrait/object modes
"""
from PIL import Image, ImageFilter, ImageDraw
from pathlib import Path
import json
from typing import Tuple, Optional


def apply_blur_background(
    subject_image_path: Path,
    original_image_path: Optional[Path] = None,
    blur_intensity: int = 10,
    output_path: Optional[Path] = None
) -> Path:
    """
    Apply blur background effect to an image with transparent background
    
    Args:
        subject_image_path: Path to image with transparent background
        original_image_path: Path to original image (optional)
        blur_intensity: Blur radius (1-50)
        output_path: Output path (optional)
    
    Returns:
        Path to output image
    """
    # Load subject image (with transparency)
    subject = Image.open(subject_image_path).convert("RGBA")
    
    if original_image_path and original_image_path.exists():
        # Method 1: Use original image for background
        original = Image.open(original_image_path).convert("RGBA")
        
        # Apply Gaussian blur to original
        blurred_bg = original.filter(ImageFilter.GaussianBlur(radius=blur_intensity))
        
        # Create result image
        result = Image.new("RGBA", subject.size, (255, 255, 255, 0))
        
        # Paste blurred background
        result.paste(blurred_bg, (0, 0))
        
        # Paste subject on top
        result.paste(subject, (0, 0), subject)
        
    else:
        # Method 2: Create blur effect from subject itself
        result = create_self_blur_background(subject, blur_intensity)
    
    # Convert to RGB for final output
    final = Image.new("RGB", result.size, (255, 255, 255))
    final.paste(result, mask=result.split()[3] if result.mode == 'RGBA' else None)
    
    # Save result
    if not output_path:
        output_path = subject_image_path.parent / f"blur_bg_{subject_image_path.name}"
    
    final.save(output_path, "PNG")
    return output_path


def create_self_blur_background(subject: Image.Image, blur_intensity: int) -> Image.Image:
    """
    Create a blur background effect using the subject itself
    
    This creates a nice effect by:
    1. Extracting colors from the subject
    2. Creating an expanded, blurred version
    3. Layering the subject on top
    """
    width, height = subject.size
    
    # Create expanded canvas for blur effect
    padding = max(50, blur_intensity * 5)
    expanded_size = (width + padding * 2, height + padding * 2)
    
    # Create expanded image with subject colors
    expanded = Image.new("RGBA", expanded_size, (255, 255, 255, 0))
    
    # Get dominant colors from subject
    # Create a color wash background
    colors = extract_dominant_colors(subject)
    if colors:
        draw = ImageDraw.Draw(expanded)
        # Create gradient-like effect with dominant colors
        for i, color in enumerate(colors[:3]):  # Use top 3 colors
            y_start = i * expanded_size[1] // 3
            y_end = (i + 1) * expanded_size[1] // 3
            for y in range(y_start, y_end):
                alpha = 128  # Semi-transparent
                draw.rectangle([(0, y), (expanded_size[0], y + 1)], 
                             fill=color + (alpha,))
    
    # Place subject in center of expanded canvas
    paste_pos = (padding, padding)
    expanded.paste(subject, paste_pos, subject)
    
    # Apply strong blur
    blurred = expanded.filter(ImageFilter.GaussianBlur(radius=blur_intensity * 2))
    
    # Crop back to original size
    crop_box = (padding, padding, padding + width, padding + height)
    background = blurred.crop(crop_box)
    
    # Create final image
    result = Image.new("RGBA", subject.size, (255, 255, 255, 0))
    result.paste(background, (0, 0))
    result.paste(subject, (0, 0), subject)
    
    return result


def extract_dominant_colors(image: Image.Image, num_colors: int = 5) -> list:
    """Extract dominant colors from an image"""
    # Convert to RGB if necessary
    if image.mode != "RGB":
        rgb_image = Image.new("RGB", image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[3] if image.mode == "RGBA" else None)
        image = rgb_image
    
    # Resize for faster processing
    image = image.resize((150, 150), Image.Resampling.LANCZOS)
    
    # Get colors
    colors = image.getcolors(150 * 150)
    if not colors:
        return [(200, 200, 200)]  # Default gray
    
    # Sort by frequency
    colors.sort(key=lambda x: x[0], reverse=True)
    
    # Return top colors
    return [color[1] for color in colors[:num_colors]]


def process_blur_background_job(
    job_id: str,
    background_params: dict,
    storage_path: Path = Path("./storage")
) -> dict:
    """
    Process blur background for a job
    
    Args:
        job_id: Job ID to process
        background_params: Background parameters including blur intensity
        storage_path: Base storage path
    
    Returns:
        Result dictionary
    """
    results_dir = storage_path / "results" / job_id
    
    # Find the portrait/object result
    portrait_path = results_dir / "portrait_removed.png"
    object_path = results_dir / "object_segmented.png"
    
    if portrait_path.exists():
        subject_path = portrait_path
    elif object_path.exists():
        subject_path = object_path
    else:
        raise FileNotFoundError(f"No subject image found for job {job_id}")
    
    # Get blur intensity
    blur_intensity = background_params.get("blur_intensity", 10)
    blur_intensity = max(1, min(50, blur_intensity))  # Clamp between 1-50
    
    # Check for original image
    uploads_dir = storage_path / "uploads" / job_id
    original_path = None
    
    if uploads_dir.exists():
        # Find original image
        for ext in ['.png', '.jpg', '.jpeg', '.webp']:
            for file in uploads_dir.glob(f"*{ext}"):
                original_path = file
                break
    
    # Apply blur background
    output_path = results_dir / "background_replaced.png"
    result_path = apply_blur_background(
        subject_path,
        original_path,
        blur_intensity,
        output_path
    )
    
    # Create metadata
    metadata = {
        "background_type": "blur",
        "blur_intensity": blur_intensity,
        "original_image_used": original_path is not None,
        "timestamp": Path(result_path).stat().st_mtime
    }
    
    with open(results_dir / "blur_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)
    
    return {
        "success": True,
        "output_path": str(result_path),
        "metadata": metadata
    }


if __name__ == "__main__":
    # Test the blur background processor
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python blur_background_processor.py <image_path> [blur_intensity]")
        sys.exit(1)
    
    image_path = Path(sys.argv[1])
    blur_intensity = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    if not image_path.exists():
        print(f"Error: Image not found: {image_path}")
        sys.exit(1)
    
    print(f"Applying blur background to {image_path} with intensity {blur_intensity}")
    result = apply_blur_background(image_path, blur_intensity=blur_intensity)
    print(f"Result saved to: {result}")