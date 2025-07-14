#!/usr/bin/env python3
"""Create debug visualization showing grid overlay"""

from PIL import Image, ImageDraw
import numpy as np

def create_grid_debug():
    # Load original image
    img = Image.open("icons.jpeg")
    img_array = np.array(img)
    
    # Grid configuration
    rows, cols = 3, 4
    h, w = img_array.shape[:2]
    cell_h = h // rows
    cell_w = w // cols
    
    # Create overlay
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay)
    
    # Draw grid lines
    for r in range(rows + 1):
        y = min(r * cell_h, h - 1)
        draw.line([(0, y), (w, y)], fill='red', width=3)
    
    for c in range(cols + 1):
        x = min(c * cell_w, w - 1)
        draw.line([(x, 0), (x, h)], fill='red', width=3)
    
    # Label each cell
    for r in range(rows):
        for c in range(cols):
            cx = c * cell_w + cell_w // 2
            cy = r * cell_h + cell_h // 2
            label = f"R{r+1}C{c+1}"
            
            # Add text background
            text_bbox = draw.textbbox((0, 0), label)
            text_w = text_bbox[2] - text_bbox[0]
            text_h = text_bbox[3] - text_bbox[1]
            
            draw.rectangle(
                [cx - text_w//2 - 5, cy - text_h//2 - 5, 
                 cx + text_w//2 + 5, cy + text_h//2 + 5],
                fill='white', outline='black'
            )
            
            draw.text((cx - text_w//2, cy - text_h//2), label, 
                     fill='black')
    
    # Add title
    draw.text((10, 10), "Grid Overlay - 3 rows x 4 cols", fill='white', stroke_width=2, stroke_fill='black')
    draw.text((10, 40), f"Cell size: {cell_w}x{cell_h} pixels", fill='white', stroke_width=2, stroke_fill='black')
    
    overlay.save("grid_debug.png")
    print("✅ Created grid_debug.png showing grid overlay")

if __name__ == "__main__":
    create_grid_debug()