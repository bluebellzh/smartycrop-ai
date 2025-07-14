#!/usr/bin/env python3
"""
Analyze background removal issues in extracted icons
"""

import numpy as np
from PIL import Image
import cv2
from pathlib import Path
import json
from collections import Counter
import matplotlib.pyplot as plt

def analyze_icon_transparency(icon_path):
    """Analyze transparency and background colors in an icon"""
    img = Image.open(icon_path)
    if img.mode != 'RGBA':
        return None
    
    img_array = np.array(img)
    alpha = img_array[:,:,3]
    rgb = img_array[:,:,:3]
    
    # Calculate transparency percentage
    transparent_pixels = np.sum(alpha < 255)
    total_pixels = alpha.size
    transparency_percent = (transparent_pixels / total_pixels) * 100
    
    # Analyze edge colors (potential background remnants)
    edge_width = 5
    edge_pixels = []
    h, w = alpha.shape
    
    # Get edge pixels that are not transparent
    # Top edge
    mask = alpha[:edge_width, :] > 128
    edge_pixels.extend(rgb[:edge_width, :][mask].reshape(-1, 3))
    # Bottom edge
    mask = alpha[-edge_width:, :] > 128
    edge_pixels.extend(rgb[-edge_width:, :][mask].reshape(-1, 3))
    # Left edge
    mask = alpha[:, :edge_width] > 128
    edge_pixels.extend(rgb[:, :edge_width][mask].reshape(-1, 3))
    # Right edge
    mask = alpha[:, -edge_width:] > 128
    edge_pixels.extend(rgb[:, -edge_width:][mask].reshape(-1, 3))
    
    # Find dominant edge colors
    edge_colors = []
    if edge_pixels:
        edge_pixels = np.array(edge_pixels)
        # Cluster similar colors
        unique_colors = {}
        for pixel in edge_pixels:
            color_key = tuple(pixel // 10 * 10)  # Group similar colors
            unique_colors[color_key] = unique_colors.get(color_key, 0) + 1
        
        # Get top 3 colors
        sorted_colors = sorted(unique_colors.items(), key=lambda x: x[1], reverse=True)[:3]
        edge_colors = [(np.array(color), count) for color, count in sorted_colors]
    
    # Check for background color patterns
    corner_colors = []
    corner_size = 10
    corners = [
        rgb[:corner_size, :corner_size][alpha[:corner_size, :corner_size] > 128],
        rgb[:corner_size, -corner_size:][alpha[:corner_size, -corner_size:] > 128],
        rgb[-corner_size:, :corner_size][alpha[-corner_size:, :corner_size] > 128],
        rgb[-corner_size:, -corner_size:][alpha[-corner_size:, -corner_size:] > 128]
    ]
    
    for corner in corners:
        if corner.size > 0:
            corner_colors.append(np.mean(corner.reshape(-1, 3), axis=0))
    
    return {
        'transparency_percent': transparency_percent,
        'edge_colors': edge_colors,
        'corner_colors': corner_colors,
        'has_opaque_edges': len(edge_pixels) > total_pixels * 0.1,
        'alpha_stats': {
            'min': np.min(alpha),
            'max': np.max(alpha),
            'mean': np.mean(alpha)
        }
    }

def visualize_background_issues(icon_path, output_path):
    """Create visualization showing background removal issues"""
    img = Image.open(icon_path)
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    img_array = np.array(img)
    alpha = img_array[:,:,3]
    rgb = img_array[:,:,:3]
    
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original with transparency
    axes[0, 0].imshow(img)
    axes[0, 0].set_title('Original Icon')
    axes[0, 0].axis('off')
    
    # Alpha channel
    axes[0, 1].imshow(alpha, cmap='gray')
    axes[0, 1].set_title('Alpha Channel')
    axes[0, 1].axis('off')
    
    # Edge detection on alpha
    edges = cv2.Canny(alpha, 50, 150)
    axes[0, 2].imshow(edges, cmap='gray')
    axes[0, 2].set_title('Alpha Edges')
    axes[0, 2].axis('off')
    
    # Color analysis - find potential background colors
    # Create mask of semi-transparent pixels
    semi_transparent = (alpha > 10) & (alpha < 245)
    axes[1, 0].imshow(semi_transparent, cmap='hot')
    axes[1, 0].set_title('Semi-transparent Pixels')
    axes[1, 0].axis('off')
    
    # Show RGB where alpha is not fully transparent
    visible_mask = alpha > 10
    visible_rgb = rgb.copy()
    visible_rgb[~visible_mask] = 255
    axes[1, 1].imshow(visible_rgb)
    axes[1, 1].set_title('Visible Pixels Only')
    axes[1, 1].axis('off')
    
    # Highlight potential background remnants
    # Look for large uniform color regions
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    # Apply morphological operations to find uniform regions
    kernel = np.ones((5,5), np.uint8)
    gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
    uniform_regions = gradient < 10
    axes[1, 2].imshow(uniform_regions, cmap='hot')
    axes[1, 2].set_title('Uniform Color Regions')
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()

def analyze_extraction_results(results_dir):
    """Analyze all icons in a results directory"""
    results_path = Path(results_dir)
    icons_dir = results_path / "icons"
    
    if not icons_dir.exists():
        print(f"No icons directory found in {results_dir}")
        return
    
    print(f"\n🔍 Analyzing icons in: {results_dir}")
    print("=" * 60)
    
    issues = []
    
    for icon_path in sorted(icons_dir.glob("*.png")):
        analysis = analyze_icon_transparency(icon_path)
        
        if analysis:
            print(f"\n📍 {icon_path.name}:")
            print(f"   Transparency: {analysis['transparency_percent']:.1f}%")
            print(f"   Alpha range: {analysis['alpha_stats']['min']}-{analysis['alpha_stats']['max']}")
            
            if analysis['has_opaque_edges']:
                print("   ⚠️  Has opaque edges (potential background remnants)")
                
            if analysis['edge_colors']:
                print("   Edge colors:")
                for color, count in analysis['edge_colors'][:2]:
                    print(f"     - RGB{tuple(color.astype(int))}: {count} pixels")
            
            # Flag potential issues
            if analysis['transparency_percent'] < 20:
                issues.append((icon_path.name, "Low transparency"))
                print("   ❌ Low transparency - likely has background")
            elif analysis['has_opaque_edges'] and analysis['transparency_percent'] < 50:
                issues.append((icon_path.name, "Opaque edges with medium transparency"))
                print("   ⚠️  Partial background removal")
    
    # Load metadata if available
    metadata_path = results_path / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path) as f:
            metadata = json.load(f)
        print(f"\n📊 Extraction metadata:")
        print(f"   Background color: RGB{metadata.get('background_color', 'Unknown')}")
        print(f"   Grid: {metadata.get('grid', 'Unknown')}")
    
    if issues:
        print(f"\n⚠️  Found {len(issues)} icons with potential background issues:")
        for name, issue in issues:
            print(f"   - {name}: {issue}")
    else:
        print("\n✅ All icons have good transparency!")
    
    return issues

def compare_extraction_methods():
    """Compare different extraction results"""
    test_dirs = [
        "storage/results/test-simple",
        "perfect_icons",
        "animal_moods_clean_edges"
    ]
    
    for test_dir in test_dirs:
        if Path(test_dir).exists():
            analyze_extraction_results(test_dir)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze background removal in extracted icons')
    parser.add_argument('path', help='Path to results directory or specific icon')
    parser.add_argument('--visualize', '-v', action='store_true', 
                       help='Create visualization for icons with issues')
    
    args = parser.parse_args()
    
    path = Path(args.path)
    
    if path.is_file() and path.suffix == '.png':
        # Analyze single icon
        analysis = analyze_icon_transparency(path)
        if analysis:
            print(f"\n📍 {path.name}:")
            print(f"   Transparency: {analysis['transparency_percent']:.1f}%")
            print(f"   Has opaque edges: {analysis['has_opaque_edges']}")
            
            if args.visualize:
                viz_path = path.parent / f"{path.stem}_analysis.png"
                visualize_background_issues(path, viz_path)
                print(f"   Visualization saved to: {viz_path}")
    else:
        # Analyze directory
        issues = analyze_extraction_results(path)
        
        if args.visualize and issues:
            # Visualize first few problematic icons
            icons_dir = path / "icons"
            for icon_name, issue in issues[:3]:
                icon_path = icons_dir / icon_name
                if icon_path.exists():
                    viz_path = path / f"{icon_path.stem}_analysis.png"
                    visualize_background_issues(icon_path, viz_path)
                    print(f"\n📸 Created visualization: {viz_path}")

if __name__ == "__main__":
    main()