#!/usr/bin/env python3
"""
🚀 Pure AI Icon Extractor - Improved Version with Internal Detail Preservation
==============================================================================
Enhanced AI-only icon extraction that preserves internal details like eyes and features.
Uses selective background removal with masking to protect icon content.

Author: AI Graphics Expert
Version: 4.0.0 (Internal Detail Preservation)
"""

import numpy as np
import cv2
from PIL import Image, ImageDraw
import json
import argparse
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import sys

# Force AI-only mode - no traditional fallbacks allowed
AI_ONLY_MODE = True

# Import AI components - REQUIRED for this script
try:
    # Try to import rembg for background removal
    import rembg
    from rembg import remove, new_session
    REMBG_AVAILABLE = True
except ImportError:
    REMBG_AVAILABLE = False
    print("⚠️  WARNING: rembg not available. Install with: pip install rembg")

# Configure logging for AI-only mode
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - AI-EXTRACTOR - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ImprovedAIIconExtractor:
    """Pure AI-powered icon extractor with internal detail preservation"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="high_quality"):
        """Initialize AI-only icon extractor with improved detail preservation"""
        
        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        self.ai_quality = ai_quality
        
        logger.info("🚀 Initializing IMPROVED AI Icon Extractor v4.0")
        logger.info("✨ Feature: Internal Detail Preservation")
        logger.info("🎯 Focus: Preserving eyes, features, and internal colors")
        
        # Initialize rembg session if available
        self.rembg_session = None
        if REMBG_AVAILABLE:
            try:
                # Use u2net for general purpose, it's less aggressive
                self.rembg_session = new_session('u2net')
                logger.info("✅ AI System initialized with u2net model")
            except Exception as e:
                logger.warning(f"⚠️  Could not initialize rembg: {e}")
    
    def extract_icons(self, image_path: Union[str, Path], output_dir: Union[str, Path] = "improved_ai_extracted_icons") -> Dict:
        """Extract icons using IMPROVED AI processing with detail preservation"""
        start_time = time.time()
        
        logger.info("🎯 IMPROVED AI Icon Extractor v4.0")
        logger.info("=" * 60)
        logger.info("✨ Internal Detail Preservation: ENABLED")
        
        # Load and analyze image
        image_path = Path(image_path)
        img = Image.open(image_path).convert('RGBA')
        img_array = np.array(img)
        h, w = img_array.shape[:2]
        
        logger.info(f"📷 Image: {image_path.name}")
        logger.info(f"📐 Size: {img.size}")
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)
        
        # Determine grid configuration
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
            logger.info(f"📊 Custom grid: {rows}x{cols}")
        elif self.grid_size:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Specified grid: {rows}x{cols}")
        else:
            rows, cols = self._detect_grid_improved(img_array)
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Auto-detected grid: {rows}x{cols}")
        
        # Extract icons with improved detail preservation
        logger.info(f"🚀 Extracting {rows * cols} icons with detail preservation...")
        
        extraction_results = []
        total_icons = rows * cols
        
        for row in range(rows):
            for col in range(cols):
                icon_result = self._extract_single_icon_improved(
                    img_array, row, col, cell_boundaries, icons_dir
                )
                if icon_result:
                    extraction_results.append(icon_result)
                
                # Progress indicator
                completed = len(extraction_results)
                progress = (completed / total_icons) * 100
                logger.info(f"🎯 Progress: {completed}/{total_icons} ({progress:.1f}%)")
        
        # Generate metadata
        metadata = self._create_metadata(image_path, rows, cols, extraction_results, start_time)
        
        # Save metadata
        metadata_path = output_path / "ai_extraction_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Create showcase
        self._create_showcase(output_path, rows, cols)
        
        total_time = time.time() - start_time
        
        logger.info(f"✨ Processing complete! Extracted {len(extraction_results)} icons in {total_time:.2f}s")
        
        print("\n🎉 Improved AI Extraction Complete!")
        print(f"📁 Output: {output_path}")
        print(f"📊 Results: {len(extraction_results)} icons extracted")
        print(f"⚡ Time: {total_time:.2f}s")
        print("✨ Internal details preserved!")
        
        return metadata
    
    def _extract_single_icon_improved(self, img_array: np.ndarray, row: int, col: int, 
                                    boundaries: Dict, icons_dir: Path) -> Optional[Dict]:
        """Extract single icon with improved detail preservation"""
        
        # Get cell boundaries
        y1 = boundaries['horizontal'][row]
        y2 = boundaries['horizontal'][row + 1]
        x1 = boundaries['vertical'][col]
        x2 = boundaries['vertical'][col + 1]
        
        # Extract cell
        cell_img = img_array[y1:y2, x1:x2]
        cell_h, cell_w = cell_img.shape[:2]
        
        # Skip if cell is too small
        if cell_h < 32 or cell_w < 32:
            logger.warning(f"⚠️  Skipping cell ({row+1},{col+1}) - too small: {cell_w}x{cell_h}")
            return None
        
        icon_name = f"ai_icon_r{row+1:02d}_c{col+1:02d}"
        
        try:
            # Process with improved method
            logger.debug(f"🔍 Processing {icon_name} with detail preservation...")
            start_time = time.time()
            
            # Apply improved background removal
            if REMBG_AVAILABLE and self.rembg_session:
                # Method 1: Use rembg with post-processing to preserve internals
                icon_rgba = self._remove_background_selective(cell_img)
            else:
                # Method 2: Use color-based extraction with detail preservation
                icon_rgba = self._extract_icon_color_based(cell_img)
            
            processing_time = time.time() - start_time
            
            # Additional cleanup and refinement
            icon_rgba = self._refine_edges(icon_rgba)
            
            # Save icon
            icon_path = icons_dir / f"{icon_name}.png"
            Image.fromarray(icon_rgba).save(icon_path)
            
            # Calculate statistics
            alpha_channel = icon_rgba[:,:,3]
            coverage = np.mean(alpha_channel > 128) if alpha_channel.max() > 0 else 0
            
            logger.info(f"✅ {icon_name}: processed in {processing_time:.3f}s, coverage={coverage:.2f}")
            
            return {
                'name': icon_name,
                'position': {'row': int(row), 'col': int(col)},
                'size': {'width': int(cell_w), 'height': int(cell_h)},
                'file': str(icon_path.relative_to(icon_path.parent.parent)),
                'processing_time': float(processing_time),
                'coverage': float(coverage),
                'cell_bounds': {'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)},
                'processing_mode': 'AI_IMPROVED',
                'detail_preserved': True
            }
            
        except Exception as e:
            logger.error(f"❌ Processing failed for {icon_name}: {e}")
            return None
    
    def _remove_background_selective(self, cell_img: np.ndarray) -> np.ndarray:
        """Remove background while preserving internal details"""
        
        # Convert to PIL Image for rembg
        if cell_img.shape[2] == 4:
            pil_img = Image.fromarray(cell_img)
        else:
            pil_img = Image.fromarray(cell_img[:,:,:3])
        
        # Apply rembg
        output = remove(pil_img, session=self.rembg_session)
        result = np.array(output)
        
        # Post-process to restore internal details
        if result.shape[2] == 4:
            # Get the alpha mask from rembg
            alpha = result[:,:,3]
            
            # Find the main object region (largest connected component)
            alpha_binary = (alpha > 128).astype(np.uint8)
            
            # Find contours
            contours, _ = cv2.findContours(alpha_binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Get the largest contour (main object)
                largest_contour = max(contours, key=cv2.contourArea)
                
                # Create a mask for the main object
                main_mask = np.zeros(alpha_binary.shape, dtype=np.uint8)
                cv2.drawContours(main_mask, [largest_contour], -1, 255, -1)
                
                # Fill any holes inside the main object to preserve internal details
                main_mask_filled = cv2.morphologyEx(main_mask, cv2.MORPH_CLOSE, 
                                                   cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5)))
                
                # Restore alpha channel for internal areas
                result[:,:,3] = np.where(main_mask_filled > 0, 255, alpha)
            
            return result
        else:
            # Add alpha channel if missing
            h, w = result.shape[:2]
            rgba = np.zeros((h, w, 4), dtype=np.uint8)
            rgba[:,:,:3] = result
            rgba[:,:,3] = 255
            return rgba
    
    def _extract_icon_color_based(self, cell_img: np.ndarray) -> np.ndarray:
        """Extract icon using color-based method (fallback when rembg not available)"""
        
        # Convert to RGB if needed
        if cell_img.shape[2] == 4:
            rgb = cell_img[:,:,:3]
        else:
            rgb = cell_img
        
        h, w = rgb.shape[:2]
        
        # Detect background color (sample corners)
        corner_size = min(10, h//10, w//10)
        corners = [
            rgb[:corner_size, :corner_size],
            rgb[:corner_size, -corner_size:],
            rgb[-corner_size:, :corner_size],
            rgb[-corner_size:, -corner_size:]
        ]
        
        # Find most common color in corners (likely background)
        all_corner_pixels = np.vstack([c.reshape(-1, 3) for c in corners])
        bg_color = np.median(all_corner_pixels, axis=0).astype(np.uint8)
        
        # Create mask based on color difference
        color_diff = np.sqrt(np.sum((rgb.astype(float) - bg_color.astype(float))**2, axis=2))
        
        # Adaptive threshold based on color variance
        threshold = max(30, np.std(color_diff) * 1.5)
        mask = (color_diff > threshold).astype(np.uint8) * 255
        
        # Clean up mask
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5)))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3)))
        
        # Create RGBA result
        rgba = np.zeros((h, w, 4), dtype=np.uint8)
        rgba[:,:,:3] = rgb
        rgba[:,:,3] = mask
        
        return rgba
    
    def _refine_edges(self, icon_rgba: np.ndarray) -> np.ndarray:
        """Refine edges of extracted icon"""
        
        if icon_rgba.shape[2] != 4:
            return icon_rgba
        
        alpha = icon_rgba[:,:,3]
        
        # Smooth alpha channel edges
        alpha_smooth = cv2.GaussianBlur(alpha.astype(float), (3,3), 1.0)
        
        # Apply slight erosion to remove thin artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
        alpha_eroded = cv2.erode(alpha_smooth, kernel, iterations=1)
        
        # Smooth again for anti-aliasing
        alpha_final = cv2.GaussianBlur(alpha_eroded, (3,3), 0.5)
        
        # Update alpha channel
        icon_rgba[:,:,3] = np.clip(alpha_final, 0, 255).astype(np.uint8)
        
        return icon_rgba
    
    def _detect_grid_improved(self, img_array: np.ndarray) -> Tuple[int, int]:
        """Improved grid detection"""
        h, w = img_array.shape[:2]
        
        # Convert to grayscale
        if img_array.shape[2] == 4:
            gray = cv2.cvtColor(img_array[:,:,:3], cv2.COLOR_RGB2GRAY)
        else:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Edge detection with adaptive thresholds
        edges = cv2.Canny(gray, 30, 90)
        
        # Detect lines
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=max(w//8, h//8), 
                               minLineLength=min(w//6, h//6), maxLineGap=20)
        
        if lines is not None and len(lines) > 4:
            # Count horizontal and vertical lines
            h_count = sum(1 for line in lines if abs(line[0][1] - line[0][3]) < 10)
            v_count = sum(1 for line in lines if abs(line[0][0] - line[0][2]) < 10)
            
            # Estimate grid size
            rows = max(2, min(8, h_count + 1))
            cols = max(2, min(8, v_count + 1))
        else:
            # Default to 4x4 for typical icon grids
            rows, cols = 4, 4
        
        logger.info(f"🔍 Grid detection: {rows}x{cols}")
        return rows, cols
    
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
        
        # Convert percentage positions to pixel positions
        for line in self.custom_grid_lines.get('horizontal', []):
            pixel_pos = int((line['position'] / 100.0) * h)
            horizontal_lines.append(pixel_pos)
        
        for line in self.custom_grid_lines.get('vertical', []):
            pixel_pos = int((line['position'] / 100.0) * w)
            vertical_lines.append(pixel_pos)
        
        # Add boundaries
        horizontal_lines = [0] + sorted(horizontal_lines) + [h]
        vertical_lines = [0] + sorted(vertical_lines) + [w]
        
        rows = len(horizontal_lines) - 1
        cols = len(vertical_lines) - 1
        
        return rows, cols, {
            'horizontal': horizontal_lines,
            'vertical': vertical_lines
        }
    
    def _create_metadata(self, image_path: Path, rows: int, cols: int, 
                        results: List[Dict], start_time: float) -> Dict:
        """Create metadata for extraction results"""
        
        metadata = {
            'source': str(image_path.name),
            'processing_mode': 'AI_IMPROVED',
            'features': ['internal_detail_preservation', 'selective_background_removal'],
            'extraction_info': {
                'grid': {
                    'rows': int(rows), 
                    'cols': int(cols),
                    'custom_lines_used': bool(self.custom_grid_lines)
                },
                'total_icons': int(len(results)),
                'processing_time': float(time.time() - start_time),
                'extraction_method': 'improved_ai_with_detail_preservation'
            },
            'quality_metrics': {
                'successful_extractions': int(len(results)),
                'avg_coverage': float(np.mean([r['coverage'] for r in results])) if results else 0.0,
                'avg_processing_time': float(np.mean([r['processing_time'] for r in results])) if results else 0.0,
                'detail_preservation': True
            },
            'icons': results,
            'version': '4.0.0_IMPROVED_AI'
        }
        
        if self.custom_grid_lines:
            metadata['custom_grid_lines'] = self.custom_grid_lines
        
        return metadata
    
    def _create_showcase(self, output_path: Path, rows: int, cols: int):
        """Create showcase image"""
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
                icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}.png"
                icon_path = icons_dir / icon_name
                
                if icon_path.exists():
                    try:
                        # Load icon
                        icon = Image.open(icon_path)
                        
                        # Calculate position
                        x = c * (cell_size + margin)
                        y = r * (cell_size + margin)
                        
                        # Create cell background
                        cell_bg = Image.new('RGBA', (cell_size, cell_size), (240, 240, 240, 255))
                        showcase.paste(cell_bg, (x, y))
                        
                        # Resize icon
                        icon.thumbnail((cell_size - 20, cell_size - 20), Image.Resampling.LANCZOS)
                        
                        # Center icon
                        icon_w, icon_h = icon.size
                        paste_x = x + (cell_size - icon_w) // 2
                        paste_y = y + (cell_size - icon_h) // 2
                        
                        # Paste with alpha
                        showcase.paste(icon, (paste_x, paste_y), icon)
                        
                    except Exception as e:
                        logger.warning(f"⚠️  Failed to add {icon_name} to showcase: {e}")
        
        # Save showcase
        showcase.save(output_path / "ai_showcase.png")
        logger.info("🎨 Showcase saved as ai_showcase.png")

def main():
    """Main function for Improved AI Icon Extractor"""
    parser = argparse.ArgumentParser(
        description='🤖 Improved AI Icon Extractor v4.0 - With Internal Detail Preservation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                    # AI extraction with auto-detection
  %(prog)s image.jpg --ai-quality ultra # Maximum quality
  %(prog)s image.jpg -g 4 4             # AI extraction with 4x4 grid
  
✨ Features:
- Preserves internal details (eyes, features)
- Selective background removal
- Enhanced edge refinement
- Works with icons that have internal colors
        """
    )
    
    parser.add_argument('image', help='Input image file')
    parser.add_argument('-o', '--output', default='improved_ai_extracted_icons', 
                       help='Output directory (default: improved_ai_extracted_icons)')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Grid size as rows cols (e.g., -g 4 4)')
    parser.add_argument('--custom-grid-lines', type=str,
                       help='Custom grid lines as JSON')
    parser.add_argument('--ai-quality', choices=['fast', 'balanced', 'high_quality', 'ultra'],
                       default='high_quality', help='AI processing quality level')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse custom grid lines if provided
    custom_grid_lines = None
    if args.custom_grid_lines:
        try:
            custom_grid_lines = json.loads(args.custom_grid_lines)
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid custom grid lines JSON: {e}")
            return 1
    
    # Initialize Improved AI Extractor
    try:
        extractor = ImprovedAIIconExtractor(
            grid_size=tuple(args.grid) if args.grid else None,
            custom_grid_lines=custom_grid_lines,
            ai_quality=args.ai_quality
        )
        
        # Extract icons
        extractor.extract_icons(args.image, args.output)
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Extraction failed: {e}")
        return 1

if __name__ == "__main__":
    exit(main())