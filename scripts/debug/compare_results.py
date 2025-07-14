#!/usr/bin/env python3
"""Compare extraction results"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np

def create_comparison():
    # Create comparison image
    width = 1200
    height = 600
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Load original
    original = Image.open("icons.jpeg")
    orig_small = original.resize((280, 280), Image.Resampling.LANCZOS)
    
    # Draw original
    img.paste(orig_small, (20, 100))
    draw.text((20, 70), "Original Image", fill='black')
    draw.text((20, 390), "Background: RGB(250, 238, 226)", fill='gray')
    
    # Load first icon from each method
    if Path("test_bg_removal/icons/icon_r01_c01.png").exists():
        old_icon = Image.open("test_bg_removal/icons/icon_r01_c01.png")
        old_icon_resized = old_icon.resize((150, 200), Image.Resampling.LANCZOS)
        
        # Create checkered background
        checker1 = create_checker_bg(180, 230)
        img.paste(checker1, (340, 100))
        img.paste(old_icon_resized, (355, 115), old_icon_resized)
        draw.text((340, 70), "Previous Method", fill='black')
        draw.text((340, 340), "21.7% transparent", fill='red')
    
    # Load improved icon
    improved_icon = Image.open("improved_icons/icons/icon_r01_c01.png")
    improved_icon_resized = improved_icon.resize((150, 200), Image.Resampling.LANCZOS)
    
    checker2 = create_checker_bg(180, 230)
    img.paste(checker2, (560, 100))
    img.paste(improved_icon_resized, (575, 115), improved_icon_resized)
    draw.text((560, 70), "Improved Method", fill='black')
    draw.text((560, 340), "54.4% transparent", fill='green')
    
    # Load showcase
    showcase = Image.open("improved_icons/showcase.png")
    showcase_small = showcase.resize((400, 300), Image.Resampling.LANCZOS)
    img.paste(showcase_small, (780, 100))
    draw.text((780, 70), "All Icons Extracted", fill='black')
    
    # Add title
    draw.text((20, 20), "Icon Extraction Comparison - Background Removal Improvement", fill='black')
    
    img.save("extraction_comparison.png")
    print("✅ Saved extraction_comparison.png")

def create_checker_bg(w, h):
    """Create checkered background"""
    checker = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(checker)
    for i in range(0, w, 15):
        for j in range(0, h, 15):
            if (i//15 + j//15) % 2 == 0:
                draw.rectangle([i, j, i+15, j+15], fill=(220, 220, 220, 255))
    return checker

from pathlib import Path

if __name__ == "__main__":
    create_comparison()