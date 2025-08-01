#!/usr/bin/env python3
"""
Visualize outer edge cleaning with boundary overlay
"""
import numpy as np
from PIL import Image, ImageDraw
import cv2

def visualize_cleaning():
    """Create visualization showing outer edge cleaning"""
    
    # Load images
    original = Image.open("portrait_result.png")
    cleaned = Image.open("portrait_outer_edge_cleaned.png")
    
    # Convert to arrays
    orig_array = np.array(original)
    clean_array = np.array(cleaned)
    
    h, w = orig_array.shape[:2]
    
    # Extract alpha channels
    orig_alpha = orig_array[:, :, 3]
    clean_alpha = clean_array[:, :, 3]
    
    # Find what was removed
    removed_pixels = (orig_alpha > 0) & (clean_alpha == 0)
    
    # Create visualization with boundary outline
    vis_original = original.copy()
    vis_cleaned = cleaned.copy()
    
    # Find hair boundary (solid pixels)
    solid_boundary = clean_alpha > 240
    
    # Find edge of boundary
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    boundary_dilated = cv2.dilate(solid_boundary.astype(np.uint8), kernel)
    boundary_eroded = cv2.erode(solid_boundary.astype(np.uint8), kernel)
    boundary_edge = (boundary_dilated > 0) & (boundary_eroded == 0)
    
    # Draw green outline on both images
    for img in [vis_original, vis_cleaned]:
        img_array = np.array(img)
        # Make boundary edge green
        img_array[boundary_edge] = [0, 255, 0, 255]
        # Update image
        img.paste(Image.fromarray(img_array))
    
    # Create comparison canvas
    canvas = Image.new('RGBA', (w * 2 + 30, h + 100), (255, 255, 255, 255))
    
    # Paste images
    canvas.paste(vis_original, (0, 50))
    canvas.paste(vis_cleaned, (w + 30, 50))
    
    # Add labels
    draw = ImageDraw.Draw(canvas)
    try:
        from PIL import ImageFont
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    except:
        from PIL import ImageFont
        font = ImageFont.load_default()
        small_font = font
    
    # Labels
    draw.text((w//2 - 60, 10), "Original", fill=(0, 0, 0), font=font)
    draw.text((w + w//2 - 90, 10), "Outer Edge Cleaned", fill=(0, 0, 0), font=font)
    
    # Statistics
    total_removed = np.sum(removed_pixels)
    
    # Find where removals happened
    y_coords, x_coords = np.where(removed_pixels)
    if len(y_coords) > 0:
        # Check if removals are outside the boundary
        removed_outside = removed_pixels & ~solid_boundary
        removed_inside = removed_pixels & solid_boundary
        
        outside_count = np.sum(removed_outside)
        inside_count = np.sum(removed_inside)
        
        stats_y = h + 60
        draw.text((10, stats_y), f"Removed outside boundary: {outside_count:,} pixels", 
                  fill=(0, 150, 0), font=small_font)
        draw.text((10, stats_y + 25), f"Removed inside boundary: {inside_count:,} pixels", 
                  fill=(100, 100, 100), font=small_font)
        draw.text((w + 30, stats_y), "Green line = Hair boundary", 
                  fill=(0, 200, 0), font=small_font)
    
    canvas.save("outer_edge_cleaning_visualization.png")
    print("✅ Created outer_edge_cleaning_visualization.png")
    
    # Create a zoomed view of edge cleaning
    # Find area with most changes
    kernel_large = np.ones((50, 50))
    change_density = cv2.filter2D(removed_pixels.astype(float), -1, kernel_large)
    max_y, max_x = np.unravel_index(np.argmax(change_density), change_density.shape)
    
    # Create zoom
    zoom_size = 200
    y_start = max(0, max_y - zoom_size//2)
    y_end = min(h, y_start + zoom_size)
    x_start = max(0, max_x - zoom_size//2)
    x_end = min(w, x_start + zoom_size)
    
    zoom_canvas = Image.new('RGBA', (zoom_size * 2 + 20, zoom_size + 40), (255, 255, 255, 255))
    
    orig_zoom = original.crop((x_start, y_start, x_end, y_end))
    clean_zoom = cleaned.crop((x_start, y_start, x_end, y_end))
    
    zoom_canvas.paste(orig_zoom, (0, 30))
    zoom_canvas.paste(clean_zoom, (zoom_size + 20, 30))
    
    zoom_draw = ImageDraw.Draw(zoom_canvas)
    zoom_draw.text((zoom_size//2 - 40, 5), "Before", fill=(0, 0, 0), font=small_font)
    zoom_draw.text((zoom_size + zoom_size//2 - 30, 5), "After", fill=(0, 0, 0), font=small_font)
    
    zoom_canvas.save("outer_edge_zoom.png")
    print("✅ Created outer_edge_zoom.png")

if __name__ == "__main__":
    visualize_cleaning()