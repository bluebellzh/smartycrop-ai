#!/usr/bin/env python3
"""
Quick visual analysis of extracted icons
Generates a comparison grid showing key examples
"""

import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from pathlib import Path

def create_visual_analysis():
    """Create visual analysis showing best and worst extractions"""
    
    # Load some sample extracted icons
    manual_dir = Path("test_output/manual_icons/icons")
    auto_dir = Path("test_output/auto_icons/icons")
    
    if not manual_dir.exists() or not auto_dir.exists():
        print("❌ Test output directories not found. Run test_icon_extraction.py first.")
        return
    
    # Get sample icons
    manual_icons = list(manual_dir.glob("*.png"))[:8]  # First 8 from manual
    auto_icons = list(auto_dir.glob("*.png"))[:8]      # First 8 from auto
    
    # Create comparison image
    rows = 4
    cols = 4
    cell_size = 200
    margin = 10
    header_height = 30
    
    total_width = cols * cell_size + (cols + 1) * margin
    total_height = rows * cell_size + (rows + 1) * margin + header_height * 2
    
    comparison = Image.new('RGB', (total_width, total_height), 'white')
    draw = ImageDraw.Draw(comparison)
    
    # Try to load a font, fallback to default if not available
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
        header_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
    except:
        font = ImageFont.load_default()
        header_font = font
    
    # Headers
    draw.text((10, 10), "Manual Grid (4x4) - Named Icons", fill='black', font=header_font)
    mid_y = header_height + 2 * (cell_size + margin) + margin
    draw.text((10, mid_y), "Auto-Detected Grid (12x11) - Generic Names", fill='black', font=header_font)
    
    # Draw manual icons (top 2 rows)
    for i, icon_path in enumerate(manual_icons):
        if i >= 8:
            break
        
        row = i // 4
        col = i % 4
        
        x = margin + col * (cell_size + margin)
        y = header_height + margin + row * (cell_size + margin)
        
        # Load and resize icon
        icon = Image.open(icon_path)
        
        # Calculate size to fit in cell while maintaining aspect ratio
        icon_w, icon_h = icon.size
        max_size = cell_size - 40  # Leave space for label
        
        if icon_w > icon_h:
            new_w = min(max_size, icon_w)
            new_h = int(icon_h * new_w / icon_w)
        else:
            new_h = min(max_size, icon_h)
            new_w = int(icon_w * new_h / icon_h)
        
        icon = icon.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Center icon in cell
        icon_x = x + (cell_size - new_w) // 2
        icon_y = y + (cell_size - new_h - 30) // 2
        
        # Create background with checkerboard for transparency
        cell_bg = Image.new('RGB', (cell_size, cell_size), 'white')
        
        # Add subtle grid lines
        cell_draw = ImageDraw.Draw(cell_bg)
        cell_draw.rectangle([0, 0, cell_size-1, cell_size-1], outline='lightgray')
        
        # Paste the background
        comparison.paste(cell_bg, (x, y))
        
        # Paste icon with transparency support
        if icon.mode == 'RGBA':
            comparison.paste(icon, (icon_x, icon_y), icon)
        else:
            comparison.paste(icon, (icon_x, icon_y))
        
        # Add label
        label = icon_path.stem.replace('_', ' ').title()
        # Truncate long labels
        if len(label) > 12:
            label = label[:12] + "..."
        
        # Get text size for centering
        bbox = draw.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = x + (cell_size - text_width) // 2
        text_y = y + cell_size - 25
        
        draw.text((text_x, text_y), label, fill='black', font=font)
    
    # Draw auto icons (bottom 2 rows)
    for i, icon_path in enumerate(auto_icons):
        if i >= 8:
            break
        
        row = 2 + i // 4  # Start from row 2
        col = i % 4
        
        x = margin + col * (cell_size + margin)
        y = header_height * 2 + margin + row * (cell_size + margin)
        
        # Load and resize icon
        icon = Image.open(icon_path)
        
        # Calculate size to fit in cell while maintaining aspect ratio
        icon_w, icon_h = icon.size
        max_size = cell_size - 40  # Leave space for label
        
        if icon_w > icon_h:
            new_w = min(max_size, icon_w)
            new_h = int(icon_h * new_w / icon_w)
        else:
            new_h = min(max_size, icon_h)
            new_w = int(icon_w * new_h / icon_h)
        
        icon = icon.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Center icon in cell
        icon_x = x + (cell_size - new_w) // 2
        icon_y = y + (cell_size - new_h - 30) // 2
        
        # Create background
        cell_bg = Image.new('RGB', (cell_size, cell_size), 'white')
        
        # Add subtle grid lines
        cell_draw = ImageDraw.Draw(cell_bg)
        cell_draw.rectangle([0, 0, cell_size-1, cell_size-1], outline='lightgray')
        
        # Paste the background
        comparison.paste(cell_bg, (x, y))
        
        # Paste icon with transparency support
        if icon.mode == 'RGBA':
            comparison.paste(icon, (icon_x, icon_y), icon)
        else:
            comparison.paste(icon, (icon_x, icon_y))
        
        # Add label
        label = icon_path.stem
        
        # Get text size for centering
        bbox = draw.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = x + (cell_size - text_width) // 2
        text_y = y + cell_size - 25
        
        draw.text((text_x, text_y), label, fill='black', font=font)
    
    # Save comparison
    comparison.save('visual_comparison.png')
    print("✅ Visual comparison saved to: visual_comparison.png")
    
    # Also check the showcase files
    manual_showcase = Path("test_output/manual_icons/showcase.png")
    auto_showcase = Path("test_output/auto_icons/showcase.png")
    
    if manual_showcase.exists():
        print(f"✅ Manual grid showcase: {manual_showcase}")
    if auto_showcase.exists():
        print(f"✅ Auto-detected grid showcase: {auto_showcase}")

def analyze_icon_quality():
    """Analyze specific quality metrics"""
    
    print("\n📊 Icon Quality Analysis")
    print("=" * 50)
    
    # Check manual extraction (4x4 grid)
    manual_dir = Path("test_output/manual_icons")
    if manual_dir.exists():
        manual_metadata = manual_dir / "metadata.json"
        if manual_metadata.exists():
            import json
            with open(manual_metadata, 'r') as f:
                data = json.load(f)
            
            print(f"Manual Grid (4x4):")
            print(f"  ✅ Expected icons: 16")
            print(f"  ✅ Extracted: {data['extracted']}")
            print(f"  ✅ Success rate: {data['extracted']/16:.1%}")
            print(f"  ✅ Grid accuracy: {'Perfect' if data['grid']['rows'] == 4 and data['grid']['cols'] == 4 else 'Incorrect'}")
    
    # Check auto detection 
    auto_dir = Path("test_output/auto_icons")
    if auto_dir.exists():
        auto_metadata = auto_dir / "metadata.json"
        if auto_metadata.exists():
            import json
            with open(auto_metadata, 'r') as f:
                data = json.load(f)
            
            print(f"\nAuto-Detection (icons.jpeg):")
            print(f"  📊 Detected grid: {data['grid']['cols']}x{data['grid']['rows']}")
            print(f"  ⚠️  Expected grid: 4x4 (actual content)")
            print(f"  📈 Total cells detected: {data['total_cells']}")
            print(f"  ✅ Icons extracted: {data['extracted']}")
            print(f"  📊 Extraction rate: {data['extracted']/data['total_cells']:.1%}")
    
    # Quick transparency check
    manual_icons = list(Path("test_output/manual_icons/icons").glob("*.png"))
    if manual_icons:
        print(f"\n🔍 Transparency Analysis (Manual):")
        alpha_icons = 0
        for icon_path in manual_icons[:5]:  # Check first 5
            icon = Image.open(icon_path)
            if icon.mode == 'RGBA':
                alpha_icons += 1
        print(f"  ✅ Icons with transparency: {alpha_icons}/{min(5, len(manual_icons))}")

if __name__ == "__main__":
    print("🔍 Creating visual analysis of icon extraction results...")
    create_visual_analysis()
    analyze_icon_quality()
    print("\n✨ Visual analysis complete!")