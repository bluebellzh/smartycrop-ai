#!/usr/bin/env python3
"""
Improved icon extractor focusing on proper global background detection and removal
"""

import numpy as np
from PIL import Image
import cv2
from scipy import ndimage, signal
from sklearn.cluster import DBSCAN
from pathlib import Path
from collections import Counter
import json

class PerfectIconExtractor:
    def __init__(self, grid_size=None, custom_grid_lines=None):
        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        if custom_grid_lines:
            print(f"🔧 Initialized with custom grid lines: {json.dumps(custom_grid_lines, indent=2)}")
    
    def extract_icons(self, image_path, output_dir="perfect_icons"):
        print("\n🎯 Perfect Icon Extractor")
        print("=" * 50)
        
        # Setup
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        (output_path / "icons").mkdir(exist_ok=True)
        
        # Load image
        img = Image.open(image_path)
        img_array = np.array(img.convert('RGB'))
        
        print(f"📷 Image: {Path(image_path).name}")
        print(f"📐 Size: {img.size}")
        
        # Step 1: Detect global background color
        bg_color = self._detect_global_background(img_array)
        print(f"🎨 Global background detected: RGB{tuple(bg_color.astype(int))}")
        
        # Step 2: Create mask removing global background
        mask = self._create_background_mask(img_array, bg_color)
        
        # Save debug mask
        Image.fromarray((mask * 255).astype(np.uint8)).save(
            output_path / "background_mask.png")
        
        # Step 3: Detect grid
        if self.grid_size:
            rows, cols = self.grid_size
        else:
            rows, cols = self._detect_grid(img_array, mask)
        print(f"📊 Grid: {cols}x{rows}")
        
        # Step 4: Extract each icon using full grid cells
        h, w = img_array.shape[:2]
        
        # Calculate cell boundaries based on custom grid lines or uniform division
        if self.custom_grid_lines:
            # Use custom grid line positions
            horizontal_positions = [0]  # Start at top
            vertical_positions = [0]    # Start at left
            
            # Add custom horizontal lines (convert from percentage to pixels)
            for line in sorted(self.custom_grid_lines.get('horizontal', []), key=lambda x: x['position']):
                pos = int(h * line['position'] / 100)
                horizontal_positions.append(pos)
            horizontal_positions.append(h)  # End at bottom
            
            # Add custom vertical lines (convert from percentage to pixels)
            for line in sorted(self.custom_grid_lines.get('vertical', []), key=lambda x: x['position']):
                pos = int(w * line['position'] / 100)
                vertical_positions.append(pos)
            vertical_positions.append(w)  # End at right
            
            print(f"📏 Using custom grid lines")
            print(f"   Horizontal positions: {horizontal_positions}")
            print(f"   Vertical positions: {vertical_positions}")
        else:
            # Use uniform grid division
            cell_h = h // rows
            cell_w = w // cols
            print(f"📏 Uniform cell size: {cell_w}x{cell_h} pixels")
        
        results = []
        icon_count = 0
        
        for r in range(rows):
            for c in range(cols):
                if self.custom_grid_lines:
                    # Use custom grid positions
                    y1 = horizontal_positions[r]
                    y2 = horizontal_positions[r + 1]
                    x1 = vertical_positions[c]
                    x2 = vertical_positions[c + 1]
                else:
                    # Calculate exact grid cell boundaries (full cell)
                    x1 = c * cell_w
                    y1 = r * cell_h
                    x2 = min((c + 1) * cell_w, w)
                    y2 = min((r + 1) * cell_h, h)
                
                # Extract the full cell
                cell_img = img_array[y1:y2, x1:x2]
                
                # Create mask for this cell
                cell_mask = self._create_background_mask(cell_img, bg_color)
                
                # Create RGBA image with transparency
                icon_rgba = np.zeros((cell_img.shape[0], cell_img.shape[1], 4), dtype=np.uint8)
                icon_rgba[:,:,:3] = cell_img
                icon_rgba[:,:,3] = cell_mask * 255
                
                # Save the full cell as icon
                icon_name = f"icon_r{r+1:02d}_c{c+1:02d}"
                icon_path = output_path / "icons" / f"{icon_name}.png"
                Image.fromarray(icon_rgba, 'RGBA').save(icon_path)
                
                icon_count += 1
                print(f"✅ Extracted {icon_name} (full cell: {x2-x1}x{y2-y1})")
                
                results.append({
                    'name': icon_name,
                    'grid_pos': [r, c],
                    'cell_bounds': [x1, y1, x2, y2],
                    'size': [int(x2-x1), int(y2-y1)]
                })
        
        # Save metadata
        metadata = {
            'source': Path(image_path).name,
            'grid': {'rows': rows, 'cols': cols, 'custom_lines_used': bool(self.custom_grid_lines)},
            'background_color': [int(x) for x in bg_color],
            'extraction_method': 'custom_grid_lines' if self.custom_grid_lines else 'uniform_grid',
            'icons_extracted': icon_count,
            'results': results
        }
        
        # Add custom grid lines info if available
        if self.custom_grid_lines:
            metadata['custom_grid_lines'] = self.custom_grid_lines
        else:
            metadata['cell_size'] = {'width': cell_w, 'height': cell_h}
        
        with open(output_path / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"\n✨ Complete! Extracted {icon_count} icons")
        
        # Create showcase
        self._create_showcase(output_path, rows, cols)
        
        return results
    
    def _detect_global_background(self, img_array):
        """Detect the true global background color"""
        h, w = img_array.shape[:2]
        
        # Sample from multiple regions
        samples = []
        
        # 1. Image corners (most reliable)
        corner_size = 20
        corners = [
            img_array[0:corner_size, 0:corner_size],
            img_array[0:corner_size, -corner_size:],
            img_array[-corner_size:, 0:corner_size],
            img_array[-corner_size:, -corner_size:]
        ]
        
        for corner in corners:
            samples.extend(corner.reshape(-1, 3))
        
        # 2. Image edges
        edge_width = 10
        samples.extend(img_array[0:edge_width, :].reshape(-1, 3))
        samples.extend(img_array[-edge_width:, :].reshape(-1, 3))
        samples.extend(img_array[:, 0:edge_width].reshape(-1, 3))
        samples.extend(img_array[:, -edge_width:].reshape(-1, 3))
        
        # 3. Find most common color
        color_counts = Counter(map(tuple, samples))
        most_common_colors = color_counts.most_common(10)
        
        print("\n🔍 Background color analysis:")
        for i, (color, count) in enumerate(most_common_colors[:5]):
            print(f"   {i+1}. RGB{color}: {count} samples")
        
        # The most common color in corners/edges is likely the background
        bg_color = np.array(most_common_colors[0][0])
        
        return bg_color
    
    def _create_background_mask(self, img_array, bg_color):
        """Create a mask where True = foreground (icon), False = background"""
        # Calculate color distance from background
        diff = np.abs(img_array.astype(float) - bg_color.astype(float))
        
        # Use multiple criteria
        # 1. Euclidean distance in RGB space
        color_distance = np.sqrt(np.sum(diff**2, axis=2))
        
        # 2. Maximum channel difference
        max_channel_diff = np.max(diff, axis=2)
        
        # 3. Total difference
        total_diff = np.sum(diff, axis=2)
        
        # Create mask: pixel is foreground if it's different enough from background
        # Adjust these thresholds based on your images
        mask = (color_distance > 15) | (max_channel_diff > 10) | (total_diff > 20)
        
        # Clean up the mask
        kernel = np.ones((3,3), np.uint8)
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        return mask.astype(bool)
    
    def _detect_grid(self, img_array, mask):
        """Detect grid size from the mask"""
        # Try common grid sizes
        h, w = img_array.shape[:2]
        
        common_grids = [
            (3, 4), (4, 3), (3, 3), (4, 4),
            (2, 4), (4, 2), (2, 3), (3, 2)
        ]
        
        best_grid = (3, 3)
        best_score = 0
        
        for rows, cols in common_grids:
            score = self._score_grid(mask, rows, cols)
            if score > best_score:
                best_score = score
                best_grid = (rows, cols)
        
        return best_grid
    
    def _score_grid(self, mask, rows, cols):
        """Score how well a grid fits the mask"""
        h, w = mask.shape
        cell_h = h // rows
        cell_w = w // cols
        
        filled_cells = 0
        
        for r in range(rows):
            for c in range(cols):
                y1 = r * cell_h
                x1 = c * cell_w
                y2 = min((r + 1) * cell_h, h)
                x2 = min((c + 1) * cell_w, w)
                
                cell_mask = mask[y1:y2, x1:x2]
                if np.sum(cell_mask) > 100:  # Has content
                    filled_cells += 1
        
        return filled_cells / (rows * cols)
    
    def _create_showcase(self, output_path, rows, cols):
        """Create a showcase image of all extracted icons"""
        icon_size = 100
        padding = 20
        
        showcase_w = cols * icon_size + (cols + 1) * padding
        showcase_h = rows * icon_size + (rows + 1) * padding
        
        # Create with checkerboard background to show transparency
        showcase = Image.new('RGBA', (showcase_w, showcase_h), (240, 240, 240, 255))
        
        # Add checkerboard pattern
        for x in range(0, showcase_w, 20):
            for y in range(0, showcase_h, 20):
                if ((x // 20) + (y // 20)) % 2 == 0:
                    for i in range(20):
                        for j in range(20):
                            if x + i < showcase_w and y + j < showcase_h:
                                showcase.putpixel((x + i, y + j), (220, 220, 220, 255))
        
        # Add icons
        icons_dir = output_path / "icons"
        for icon_file in sorted(icons_dir.glob("*.png")):
            parts = icon_file.stem.split('_')
            if len(parts) >= 4:
                try:
                    r = int(parts[1][1:]) - 1
                    c = int(parts[2][1:]) - 1
                    
                    icon = Image.open(icon_file)
                    icon.thumbnail((icon_size, icon_size), Image.Resampling.LANCZOS)
                    
                    x = c * (icon_size + padding) + padding + (icon_size - icon.width) // 2
                    y = r * (icon_size + padding) + padding + (icon_size - icon.height) // 2
                    
                    showcase.paste(icon, (x, y), icon)
                except:
                    pass
        
        showcase.save(output_path / "showcase.png")
        print(f"📸 Created showcase.png")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Extract icons from grid layouts')
    parser.add_argument('image', help='Input image path')
    parser.add_argument('-o', '--output', default='perfect_icons', help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Specify grid size (rows cols)')
    parser.add_argument('-c', '--custom-grid-lines', type=str,
                       help='Custom grid lines as JSON string')
    
    args = parser.parse_args()
    
    grid_size = tuple(args.grid) if args.grid else None
    custom_grid_lines = None
    
    if args.custom_grid_lines:
        try:
            custom_grid_lines = json.loads(args.custom_grid_lines)
        except json.JSONDecodeError:
            print(f"⚠️  Failed to parse custom grid lines: {args.custom_grid_lines}")
    
    extractor = PerfectIconExtractor(grid_size=grid_size, custom_grid_lines=custom_grid_lines)
    extractor.extract_icons(args.image, args.output)


if __name__ == "__main__":
    main()