#!/usr/bin/env python3
"""Analyze the problem icon to understand the teal background issue"""

from PIL import Image
import numpy as np
import cv2
from collections import Counter

def analyze_icon():
    # Load original
    original = Image.open("icons.jpeg")
    orig_array = np.array(original)
    
    # Grid is 4x3, so each cell is approximately:
    # Width: 1024/4 = 256 pixels
    # Height: 1024/3 = 341 pixels
    
    # Extract first icon region (sad face with teal background)
    icon1_region = orig_array[0:341, 0:256]
    
    print("🔍 Analyzing first icon (sad face)")
    print("=" * 50)
    
    # Convert to HSV for better color analysis
    hsv = cv2.cvtColor(icon1_region, cv2.COLOR_RGB2HSV)
    
    # Analyze color distribution
    colors = icon1_region.reshape(-1, 3)
    color_counts = Counter(map(tuple, colors))
    
    print("\n🎨 Top 10 colors:")
    for i, (color, count) in enumerate(color_counts.most_common(10)):
        pct = (count / len(colors)) * 100
        print(f"{i+1}. RGB{color}: {count:,} pixels ({pct:.1f}%)")
    
    # Find the teal/cyan background color
    print("\n🔍 Looking for teal/cyan colors (high green+blue, low red):")
    teal_colors = []
    for color, count in color_counts.items():
        r, g, b = color
        # Teal has low red, high green and blue
        if r < 150 and g > 150 and b > 150 and abs(g-b) < 30:
            teal_colors.append((color, count))
    
    teal_colors.sort(key=lambda x: x[1], reverse=True)
    for color, count in teal_colors[:5]:
        pct = (count / len(colors)) * 100
        print(f"   RGB{color}: {count:,} pixels ({pct:.1f}%)")
    
    # Check edges for background color
    print("\n📍 Edge analysis:")
    edge_pixels = []
    # Top edge
    edge_pixels.extend(icon1_region[0:5, :].reshape(-1, 3))
    # Bottom edge
    edge_pixels.extend(icon1_region[-5:, :].reshape(-1, 3))
    # Left edge
    edge_pixels.extend(icon1_region[:, 0:5].reshape(-1, 3))
    # Right edge
    edge_pixels.extend(icon1_region[:, -5:].reshape(-1, 3))
    
    edge_colors = Counter(map(tuple, edge_pixels))
    print("Top 5 edge colors:")
    for color, count in edge_colors.most_common(5):
        print(f"   RGB{color}: {count} pixels")
    
    # The actual teal color seems to be around RGB(157, 202, 195)
    # Let's check for this specific range
    print("\n🎯 Checking for specific teal range (150-165, 195-210, 190-205):")
    teal_mask = np.all([
        (icon1_region[:,:,0] >= 150) & (icon1_region[:,:,0] <= 165),
        (icon1_region[:,:,1] >= 195) & (icon1_region[:,:,1] <= 210),
        (icon1_region[:,:,2] >= 190) & (icon1_region[:,:,2] <= 205)
    ], axis=0)
    
    teal_pixel_count = np.sum(teal_mask)
    print(f"Found {teal_pixel_count:,} pixels in teal range ({(teal_pixel_count/teal_mask.size)*100:.1f}%)")
    
    # Save visualization
    viz = Image.new('RGB', (256*3, 341), 'white')
    
    # Original
    viz.paste(Image.fromarray(icon1_region), (0, 0))
    
    # Teal mask
    teal_viz = np.zeros_like(icon1_region)
    teal_viz[teal_mask] = [255, 0, 0]  # Show teal pixels in red
    teal_viz[~teal_mask] = icon1_region[~teal_mask]
    viz.paste(Image.fromarray(teal_viz), (256, 0))
    
    # Result preview (what it should look like)
    result = icon1_region.copy()
    result[teal_mask] = [255, 255, 255]  # Replace teal with white
    viz.paste(Image.fromarray(result), (512, 0))
    
    viz.save("teal_analysis.png")
    print("\n✅ Saved teal_analysis.png showing:")
    print("   Left: Original icon")
    print("   Middle: Teal pixels highlighted in red")
    print("   Right: Preview with teal removed")

if __name__ == "__main__":
    analyze_icon()