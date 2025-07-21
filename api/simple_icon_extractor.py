#!/usr/bin/env python3
"""
Simple Icon Extractor - Basic grid-based extraction without AI
"""

import numpy as np
import cv2
from PIL import Image
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class SimpleIconExtractor:
    """Simple icon extractor that divides image into grid without AI processing"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None):
        self.grid_size = grid_size or (4, 4)  # Default 4x4 grid
        self.custom_grid_lines = custom_grid_lines
    
    def extract_icons(self, image_path: str, output_dir: str = "extracted_icons") -> Dict:
        """Extract icons by simple grid division"""
        # Load image
        image_path = Path(image_path)
        img = Image.open(image_path).convert('RGBA')
        img_array = np.array(img)
        h, w = img_array.shape[:2]
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)
        
        # Determine grid
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
        else:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
        
        # Extract icons
        extraction_results = []
        for row in range(rows):
            for col in range(cols):
                icon_result = self._extract_single_icon(
                    img_array, row, col, cell_boundaries, icons_dir
                )
                if icon_result:
                    extraction_results.append(icon_result)
        
        # Create metadata
        metadata = {
            'source': str(image_path.name),
            'extraction_info': {
                'grid': {'rows': rows, 'cols': cols},
                'total_icons': len(extraction_results),
                'extraction_method': 'simple_grid'
            },
            'icons': extraction_results
        }
        
        # Save metadata
        metadata_path = output_path / "extraction_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Create showcase
        self._create_showcase(output_path, rows, cols)
        
        return metadata
    
    def _extract_single_icon(self, img_array: np.ndarray, row: int, col: int, 
                           boundaries: Dict, icons_dir: Path) -> Optional[Dict]:
        """Extract single icon from grid cell"""
        y1 = boundaries['horizontal'][row]
        y2 = boundaries['horizontal'][row + 1]
        x1 = boundaries['vertical'][col]
        x2 = boundaries['vertical'][col + 1]
        
        # Extract cell
        cell_img = img_array[y1:y2, x1:x2]
        cell_h, cell_w = cell_img.shape[:2]
        
        # Skip if too small
        if cell_h < 32 or cell_w < 32:
            return None
        
        icon_name = f"icon_r{row+1:02d}_c{col+1:02d}"
        icon_path = icons_dir / f"{icon_name}.png"
        
        # Save icon
        Image.fromarray(cell_img).save(icon_path)
        
        return {
            'name': icon_name,
            'position': {'row': row, 'col': col},
            'size': {'width': cell_w, 'height': cell_h},
            'file': str(icon_path.relative_to(icon_path.parent.parent))
        }
    
    def _calculate_uniform_grid(self, h: int, w: int, rows: int, cols: int) -> Dict:
        """Calculate uniform grid boundaries"""
        horizontal = [int(i * h / rows) for i in range(rows + 1)]
        vertical = [int(i * w / cols) for i in range(cols + 1)]
        
        return {
            'horizontal': horizontal,
            'vertical': vertical
        }
    
    def _calculate_custom_grid(self, h: int, w: int) -> Tuple[int, int, Dict]:
        """Calculate custom grid boundaries from percentage positions"""
        horizontal_lines = []
        vertical_lines = []
        
        for line in self.custom_grid_lines.get('horizontal', []):
            pixel_pos = int((line['position'] / 100.0) * h)
            horizontal_lines.append(pixel_pos)
        
        for line in self.custom_grid_lines.get('vertical', []):
            pixel_pos = int((line['position'] / 100.0) * w)
            vertical_lines.append(pixel_pos)
        
        horizontal_lines = [0] + sorted(horizontal_lines) + [h]
        vertical_lines = [0] + sorted(vertical_lines) + [w]
        
        rows = len(horizontal_lines) - 1
        cols = len(vertical_lines) - 1
        
        return rows, cols, {
            'horizontal': horizontal_lines,
            'vertical': vertical_lines
        }
    
    def _create_showcase(self, output_path: Path, rows: int, cols: int):
        """Create simple showcase image"""
        icons_dir = output_path / "icons"
        
        # Calculate showcase dimensions
        cell_size = 200
        margin = 10
        showcase_w = cols * cell_size + (cols - 1) * margin
        showcase_h = rows * cell_size + (rows - 1) * margin
        
        # Create showcase canvas
        showcase = Image.new('RGBA', (showcase_w, showcase_h), (255, 255, 255, 255))
        
        for r in range(rows):
            for c in range(cols):
                icon_name = f"icon_r{r+1:02d}_c{c+1:02d}.png"
                icon_path = icons_dir / icon_name
                
                if icon_path.exists():
                    try:
                        icon = Image.open(icon_path)
                        
                        # Calculate position
                        x = c * (cell_size + margin)
                        y = r * (cell_size + margin)
                        
                        # Resize icon
                        icon.thumbnail((cell_size - 20, cell_size - 20), Image.Resampling.LANCZOS)
                        
                        # Center icon in cell
                        icon_w, icon_h = icon.size
                        paste_x = x + (cell_size - icon_w) // 2
                        paste_y = y + (cell_size - icon_h) // 2
                        
                        # Paste icon
                        showcase.paste(icon, (paste_x, paste_y), icon if icon.mode == 'RGBA' else None)
                        
                    except Exception:
                        pass
        
        # Save showcase
        showcase.save(output_path / "showcase.png")


# Compatibility class names
PureAIIconExtractor = SimpleIconExtractor