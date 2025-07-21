"""
Quick patch to improve portrait background removal quality

Apply this patch to the existing background.py file to get immediate improvements.
"""

# Replace the _remove_background function in background.py with this improved version:


async def _remove_background(image_data: bytes, output_format: str = "png") -> bytes:
    """
    Remove background from image using AI/ML service

    IMPROVED VERSION: Uses portrait-specific model and alpha matting
    """
    from rembg import remove
    from PIL import Image, ImageFilter
    import numpy as np

    # Detect if this is likely a portrait image
    img_check = Image.open(io.BytesIO(image_data))
    width, height = img_check.size
    aspect_ratio = height / width
    is_portrait = 0.5 <= aspect_ratio <= 2.0  # Common portrait aspect ratios

    # Select appropriate model and parameters
    if is_portrait:
        # Use portrait-specific model with alpha matting for better edges
        output = remove(
            image_data,
            model="u2net_human_seg",  # Portrait-specific model
            alpha_matting=True,  # Enable alpha matting for better edges
            alpha_matting_foreground_threshold=270,
            alpha_matting_background_threshold=0,
            alpha_matting_erode_size=5,
            alpha_matting_base_size=2000,
        )
    else:
        # Use general model for non-portrait images
        output = remove(
            image_data,
            model="u2net",
            alpha_matting=True,
            alpha_matting_foreground_threshold=240,
            alpha_matting_background_threshold=50,
            alpha_matting_erode_size=10,
        )

    # Post-process for better quality
    img = Image.open(io.BytesIO(output))

    # Ensure RGBA mode
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    # Apply edge smoothing for portraits (helps with hair)
    if is_portrait:
        # Extract alpha channel
        img_array = np.array(img)
        alpha = img_array[:, :, 3]

        # Create smoothed version
        alpha_pil = Image.fromarray(alpha)
        alpha_smooth = alpha_pil.filter(ImageFilter.GaussianBlur(radius=0.5))

        # Blend only at edges
        alpha_smooth_array = np.array(alpha_smooth)
        edge_mask = (alpha > 10) & (alpha < 245)
        alpha[edge_mask] = (
            alpha[edge_mask] * 0.3 + alpha_smooth_array[edge_mask] * 0.7
        ).astype(np.uint8)

        # Update image
        img_array[:, :, 3] = alpha
        img = Image.fromarray(img_array)

    # Save with optimal settings
    output_buffer = io.BytesIO()

    if output_format == "png":
        img.save(output_buffer, format="PNG", optimize=True)
    elif output_format == "webp":
        img.save(output_buffer, format="WEBP", quality=95, lossless=True)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")

    return output_buffer.getvalue()


# INSTRUCTIONS TO APPLY PATCH:
# 1. Open api/worker/tasks/background.py
# 2. Find the _remove_background function (around line 320)
# 3. Replace the entire function with the improved version above
# 4. Add these imports at the top of the file if not present:
#    import numpy as np
#    from PIL import ImageFilter
# 5. Restart the worker to apply changes
