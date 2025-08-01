#!/usr/bin/env python3
"""
Debug the cleaning process to see what's happening
"""
import numpy as np
from PIL import Image
import sys
sys.path.append('./api')

def debug_cleaning():
    """Debug the cleaning process"""
    
    # Load images
    original = Image.open("portrait_result.png")
    cleaned = Image.open("portrait_final_result.png")
    
    # Convert to arrays
    orig_array = np.array(original)
    clean_array = np.array(cleaned)
    
    print(f"Original shape: {orig_array.shape}")
    print(f"Cleaned shape: {clean_array.shape}")
    
    # Compare alpha channels
    orig_alpha = orig_array[:, :, 3]
    clean_alpha = clean_array[:, :, 3]
    
    # Find differences
    alpha_diff = np.abs(orig_alpha.astype(float) - clean_alpha.astype(float))
    
    # Count changed pixels
    changed_pixels = alpha_diff > 0
    num_changed = np.sum(changed_pixels)
    
    print(f"\nAlpha channel analysis:")
    print(f"Changed pixels: {num_changed:,}")
    print(f"Max alpha difference: {np.max(alpha_diff)}")
    print(f"Mean alpha difference: {np.mean(alpha_diff):.2f}")
    
    # Find removed pixels (alpha reduced to 0)
    removed_pixels = (orig_alpha > 0) & (clean_alpha == 0)
    num_removed = np.sum(removed_pixels)
    print(f"Pixels removed (alpha -> 0): {num_removed:,}")
    
    # Find reduced pixels (alpha reduced but not to 0)
    reduced_pixels = (orig_alpha > clean_alpha) & (clean_alpha > 0)
    num_reduced = np.sum(reduced_pixels)
    print(f"Pixels reduced (alpha lowered): {num_reduced:,}")
    
    # Check RGB differences
    rgb_orig = orig_array[:, :, :3]
    rgb_clean = clean_array[:, :, :3]
    rgb_diff = np.sum(np.abs(rgb_orig.astype(float) - rgb_clean.astype(float)), axis=2)
    rgb_changed = rgb_diff > 0
    print(f"\nRGB channel analysis:")
    print(f"RGB changed pixels: {np.sum(rgb_changed):,}")
    
    # Visualize differences
    if num_changed > 0:
        # Create difference visualization
        diff_img = np.zeros((orig_array.shape[0], orig_array.shape[1], 4), dtype=np.uint8)
        diff_img[:, :] = [255, 255, 255, 255]  # White background
        
        # Red for removed pixels
        diff_img[removed_pixels] = [255, 0, 0, 255]
        
        # Yellow for reduced pixels  
        diff_img[reduced_pixels] = [255, 255, 0, 255]
        
        # Blue for RGB changes
        rgb_only_changed = rgb_changed & ~changed_pixels
        diff_img[rgb_only_changed] = [0, 0, 255, 255]
        
        diff_image = Image.fromarray(diff_img)
        diff_image.save("cleaning_diff_visualization.png")
        print(f"\n✅ Saved difference visualization to cleaning_diff_visualization.png")
        print("Red = removed pixels, Yellow = reduced alpha, Blue = RGB changes only")
        
        # Find where changes are concentrated
        y_coords, x_coords = np.where(changed_pixels)
        if len(y_coords) > 0:
            print(f"\nChange locations:")
            print(f"Y range: {np.min(y_coords)} - {np.max(y_coords)}")
            print(f"X range: {np.min(x_coords)} - {np.max(x_coords)}")
            
            # Create a zoomed view of changes
            y_center = (np.min(y_coords) + np.max(y_coords)) // 2
            x_center = (np.min(x_coords) + np.max(x_coords)) // 2
            
            zoom_size = 200
            y_start = max(0, y_center - zoom_size//2)
            y_end = min(orig_array.shape[0], y_start + zoom_size)
            x_start = max(0, x_center - zoom_size//2)
            x_end = min(orig_array.shape[1], x_start + zoom_size)
            
            # Create zoom comparison
            zoom_canvas = Image.new('RGBA', (zoom_size * 2 + 20, zoom_size + 40), (255, 255, 255, 255))
            
            orig_zoom = original.crop((x_start, y_start, x_end, y_end))
            clean_zoom = cleaned.crop((x_start, y_start, x_end, y_end))
            
            zoom_canvas.paste(orig_zoom, (0, 20))
            zoom_canvas.paste(clean_zoom, (zoom_size + 20, 20))
            
            zoom_canvas.save("cleaning_zoom_comparison.png")
            print(f"\n✅ Saved zoomed comparison to cleaning_zoom_comparison.png")
    else:
        print("\n⚠️ No differences found between images!")
        
    # Test the cleaning algorithm directly
    print("\nTesting cleaning algorithm directly...")
    from portrait_ultra_clean_final import PortraitUltraCleanFinal
    
    cleaner = PortraitUltraCleanFinal()
    
    # Get intermediate results
    h, w = orig_array.shape[:2]
    rgb = orig_array[:, :, :3]
    alpha = orig_array[:, :, 3]
    
    hair_zone, face_zone = cleaner._define_zones(h, w)
    hair_color_info = cleaner._identify_hair_color(rgb, alpha, hair_zone)
    edge_artifacts = cleaner._find_edge_artifacts(rgb, alpha, hair_zone, face_zone, hair_color_info)
    internal_artifacts = cleaner._find_internal_artifacts(rgb, alpha, hair_zone, face_zone, hair_color_info)
    
    print(f"\nAlgorithm detection results:")
    print(f"Hair color detected: RGB{hair_color_info['dominant_color']}")
    print(f"Edge artifacts found: {np.sum(edge_artifacts):,} pixels")
    print(f"Internal artifacts found: {np.sum(internal_artifacts):,} pixels")
    print(f"Total artifacts: {np.sum(edge_artifacts | internal_artifacts):,} pixels")

if __name__ == "__main__":
    debug_cleaning()