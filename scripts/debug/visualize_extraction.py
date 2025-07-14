#!/usr/bin/env python3
"""Visualize the extraction process for debugging"""

from PIL import Image, ImageDraw
import numpy as np
from pathlib import Path

def visualize_extraction():
    # Load original image
    original = Image.open("icons.jpeg")
    
    # Load first extracted icon
    icon1 = Image.open("test_bg_removal/icons/icon_r01_c01.png")
    
    # Create visualization
    fig_width = 800
    fig_height = 400
    viz = Image.new('RGBA', (fig_width, fig_height), (255, 255, 255, 255))
    
    # Resize original to fit
    orig_small = original.resize((300, 300), Image.Resampling.LANCZOS)
    viz.paste(orig_small, (50, 50))
    
    # Draw grid on original
    draw = ImageDraw.Draw(viz)
    # Grid is 4x3
    for i in range(1, 4):
        x = 50 + i * 75
        draw.line([(x, 50), (x, 350)], fill='red', width=2)
    for i in range(1, 3):
        y = 50 + i * 100
        draw.line([(50, y), (350, y)], fill='red', width=2)
    
    # Highlight first icon position
    draw.rectangle([50, 50, 125, 150], outline='green', width=3)
    
    # Show extracted icon
    icon_display = icon1.resize((150, 200), Image.Resampling.LANCZOS)
    
    # Create checkered background to show transparency
    checker = Image.new('RGBA', (150, 200), (255, 255, 255, 255))
    checker_draw = ImageDraw.Draw(checker)
    for i in range(0, 150, 10):
        for j in range(0, 200, 10):
            if (i//10 + j//10) % 2 == 0:
                checker_draw.rectangle([i, j, i+10, j+10], fill=(200, 200, 200, 255))
    
    viz.paste(checker, (450, 100))
    viz.paste(icon_display, (450, 100), icon_display)
    
    # Add labels
    draw.text((50, 20), "Original (4x3 grid detected)", fill='black')
    draw.text((450, 70), "Extracted icon_r01_c01", fill='black')
    draw.text((450, 310), "Checkerboard shows transparency", fill='gray')
    
    # Save
    viz.save("extraction_visualization.png")
    print("✅ Saved extraction_visualization.png")
    
    # Analyze the specific icon area
    orig_array = np.array(original)
    # First icon is at approximately (0,0) to (256,341) in 1024x1024 image
    icon_region = orig_array[0:341, 0:256]
    
    # Check color distribution
    from collections import Counter
    colors = icon_region.reshape(-1, 3)
    color_counts = Counter(map(tuple, colors))
    
    print("\n🎨 Most common colors in icon region:")
    for color, count in color_counts.most_common(5):
        print(f"   RGB{color}: {count:,} pixels")

if __name__ == "__main__":
    visualize_extraction()