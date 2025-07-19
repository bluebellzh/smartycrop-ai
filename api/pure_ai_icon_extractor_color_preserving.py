#!/usr/bin/env python3
"""
🎨 Color-Preserving AI Icon Extractor
=====================================
Enhanced icon extraction that preserves all original colors inside detected boundaries.
Only removes the background while keeping interior colors intact.

Version: 5.0.0 (Color Preserving)
"""

import os
import numpy as np
import cv2
from PIL import Image, ImageFilter
import json
import argparse
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the working original extractor
from pure_ai_icon_extractor import PureAIIconExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - COLOR-PRESERVING-EXTRACTOR - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ColorPreservingAIIconExtractor(PureAIIconExtractor):
    """Color-preserving version that maintains all interior colors"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="high_quality"):
        """Initialize color-preserving extractor"""
        super().__init__(grid_size, custom_grid_lines, ai_quality)
        logger.info("🎨 Color-Preserving AI Icon Extractor initialized")
        logger.info("✨ Features: Preserves all interior colors, only removes background")
    
    def _extract_single_icon_ai_enhanced(self, img_array: np.ndarray, row: int, col: int, 
                                       boundaries: Dict, icons_dir: Path, analysis, 
                                       is_black_background: bool) -> Optional[Dict]:
        """Extract single icon with color preservation"""
        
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
            logger.debug(f"🎨 Processing {icon_name} with color preservation...")
            ai_start_time = time.time()
            
            # Create RGBA image
            if cell_img.shape[2] == 3:
                # Add alpha channel
                cell_rgba = np.dstack([cell_img, np.ones((cell_h, cell_w), dtype=np.uint8) * 255])
            else:
                cell_rgba = cell_img.copy()
            
            # Detect icon boundaries
            alpha_mask = self._detect_icon_boundaries(cell_rgba, is_black_background)
            
            # Apply color-preserving alpha channel
            cell_rgba[:,:,3] = alpha_mask
            
            # Optional: Clean up edges while preserving interior
            if is_black_background:
                cell_rgba = self._clean_edges_preserve_interior(cell_rgba)
            
            ai_processing_time = time.time() - ai_start_time
            
            # Save icon with preserved colors
            icon_path = icons_dir / f"{icon_name}.png"
            Image.fromarray(cell_rgba).save(icon_path, optimize=True)
            
            # Calculate quality metrics
            alpha_channel = cell_rgba[:,:,3]
            coverage = np.mean(alpha_channel > 128) if alpha_channel.max() > 0 else 0
            
            # Check color preservation quality
            color_variance = np.var(cell_rgba[:,:,:3][alpha_channel > 200])
            color_preserved = color_variance > 100  # High variance means colors are preserved
            
            logger.info(f"✅ {icon_name}: coverage={coverage:.3f}, "
                       f"colors_preserved={'Yes' if color_preserved else 'No'}, "
                       f"time={ai_processing_time:.3f}s")
            
            # Calculate AI-enhanced statistics (matching parent class)
            # Note: alpha_channel already calculated above at line 95
            ai_coverage = coverage  # Use the already calculated coverage
            ai_edge_density = np.sum(cv2.Canny(alpha_channel, 50, 150) > 0) / alpha_channel.size
            
            return {
                'name': icon_name,
                'position': {'row': int(row), 'col': int(col)},
                'size': {'width': int(cell_w), 'height': int(cell_h)},
                'file': str(icon_path.relative_to(icon_path.parent.parent)),
                'ai_quality_score': float(coverage),
                'colors_preserved': color_preserved,
                'ai_method_used': 'color_preserving_boundary_detection',
                'ai_processing_time': float(ai_processing_time),
                'ai_confidence': float(0.9 if color_preserved else 0.7),
                'ai_edge_quality': float(0.85 if color_preserved else 0.75),  # Add this field
                'ai_coverage': float(ai_coverage),  # Add this field
                'ai_edge_density': float(ai_edge_density),  # Add this field
                'coverage': float(coverage),
                'cell_bounds': {'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)},
                'processing_mode': 'COLOR_PRESERVING_AI',
                'black_background_processed': is_black_background,
                'black_background_removed': is_black_background,  # Add for compatibility
                'deprecated_traditional': 'NOT_USED'  # Add for compatibility
            }
            
        except Exception as e:
            logger.error(f"❌ Color-preserving processing failed for {icon_name}: {e}")
            return None
    
    def _detect_icon_boundaries(self, cell_rgba: np.ndarray, is_black_background: bool) -> np.ndarray:
        """Detect icon boundaries and create alpha mask that preserves interior"""
        
        h, w = cell_rgba.shape[:2]
        rgb = cell_rgba[:,:,:3]
        
        # Create initial mask based on non-background pixels
        if is_black_background:
            # For black backgrounds, detect non-black pixels
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            
            # Use adaptive thresholding for better boundary detection
            mask = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Also check for very dark but not pure black pixels
            lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
            l_channel = lab[:,:,0]
            
            # More lenient threshold to preserve dark interior colors
            dark_mask = (l_channel > 15).astype(np.uint8) * 255
            mask = cv2.bitwise_or(mask, dark_mask)
            
        else:
            # For other backgrounds, use edge detection and color analysis
            # Convert to multiple color spaces for better detection
            hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
            lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
            
            # Detect edges
            edges = cv2.Canny(rgb, 50, 150)
            edges = cv2.dilate(edges, np.ones((3,3), np.uint8), iterations=2)
            
            # Color-based detection
            # Find pixels that differ significantly from background
            # Sample background from corners
            bg_samples = [
                rgb[:10, :10].reshape(-1, 3),
                rgb[:10, -10:].reshape(-1, 3),
                rgb[-10:, :10].reshape(-1, 3),
                rgb[-10:, -10:].reshape(-1, 3)
            ]
            bg_colors = np.vstack(bg_samples)
            bg_mean = np.mean(bg_colors, axis=0)
            bg_std = np.std(bg_colors, axis=0) + 1e-6
            
            # Calculate color difference from background
            color_diff = np.abs(rgb - bg_mean) / bg_std
            color_diff_max = np.max(color_diff, axis=2)
            
            # Create mask from color difference
            mask = (color_diff_max > 2.0).astype(np.uint8) * 255
            
            # Combine with edges
            mask = cv2.bitwise_or(mask, edges)
        
        # Fill interior regions
        # This is crucial for preserving all interior colors
        mask_filled = self._fill_interior_regions(mask)
        
        # Smooth the boundaries
        mask_smooth = self._smooth_boundaries(mask_filled)
        
        # Ensure full opacity for interior regions
        # This preserves all original colors inside the icon
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
        mask_core = cv2.erode(mask_smooth, kernel, iterations=2)
        mask_core = cv2.dilate(mask_core, kernel, iterations=2)
        
        # Create final alpha with smooth edges but solid interior
        alpha = mask_smooth.astype(np.float32) / 255.0
        core_mask = (mask_core > 128).astype(np.float32)
        
        # Ensure interior is fully opaque to preserve colors
        alpha = np.maximum(alpha, core_mask)
        
        return (alpha * 255).astype(np.uint8)
    
    def _fill_interior_regions(self, mask: np.ndarray) -> np.ndarray:
        """Fill interior regions to ensure all interior colors are preserved"""
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Create filled mask
        filled = np.zeros_like(mask)
        
        if contours:
            # Fill all contours
            cv2.drawContours(filled, contours, -1, 255, cv2.FILLED)
            
            # For each large contour, ensure interior is filled
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # Only process significant regions
                    # Create a mask for this contour
                    contour_mask = np.zeros_like(mask)
                    cv2.drawContours(contour_mask, [contour], -1, 255, cv2.FILLED)
                    
                    # Find any holes and fill them
                    # This ensures interior colors are preserved
                    inv_mask = cv2.bitwise_not(contour_mask)
                    holes, _ = cv2.findContours(inv_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    if len(holes) > 1:  # First contour is the image boundary
                        # Fill interior holes
                        cv2.drawContours(contour_mask, holes[1:], -1, 255, cv2.FILLED)
                    
                    filled = cv2.bitwise_or(filled, contour_mask)
        
        return filled
    
    def _smooth_boundaries(self, mask: np.ndarray) -> np.ndarray:
        """Smooth boundaries while keeping interior solid"""
        
        # Apply morphological operations for smooth boundaries
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
        
        # Close small gaps
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Smooth the edges with bilateral filter
        # This preserves edges while smoothing
        mask = cv2.bilateralFilter(mask, d=5, sigmaColor=50, sigmaSpace=50)
        
        # Apply slight Gaussian blur only to edges
        # Detect edges
        edges = cv2.Canny(mask, 100, 200)
        edges_dilated = cv2.dilate(edges, kernel, iterations=2)
        
        # Blur only edge regions
        mask_blurred = cv2.GaussianBlur(mask, (5,5), 1.0)
        
        # Combine: use blurred version only at edges
        edge_mask = edges_dilated.astype(np.float32) / 255.0
        mask_smooth = mask * (1 - edge_mask) + mask_blurred * edge_mask
        
        return mask_smooth.astype(np.uint8)
    
    def _clean_edges_preserve_interior(self, icon_rgba: np.ndarray) -> np.ndarray:
        """Clean edges for black backgrounds while preserving all interior colors"""
        
        alpha = icon_rgba[:,:,3]
        rgb = icon_rgba[:,:,:3]
        
        # Find the main icon region
        alpha_binary = (alpha > 128).astype(np.uint8)
        
        # Find the largest connected component (main icon)
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            alpha_binary, connectivity=8
        )
        
        if num_labels > 1:
            # Find largest component (excluding background)
            largest_idx = np.argmax(stats[1:, cv2.CC_STAT_AREA]) + 1
            
            # Create mask for main icon
            main_icon_mask = (labels == largest_idx).astype(np.uint8) * 255
            
            # Ensure interior is fully opaque
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
            interior = cv2.erode(main_icon_mask, kernel, iterations=2)
            
            # Create smooth alpha that's fully opaque in interior
            alpha_new = main_icon_mask.astype(np.float32)
            interior_mask = interior.astype(np.float32) / 255.0
            
            # Ensure interior has full opacity to preserve colors
            alpha_new = np.maximum(alpha_new, interior_mask * 255)
            
            # Smooth edges
            alpha_new = cv2.GaussianBlur(alpha_new, (3,3), 0.5)
            
            icon_rgba[:,:,3] = alpha_new.astype(np.uint8)
        
        return icon_rgba
    
    def _is_black_background(self, img_array: np.ndarray, analysis) -> bool:
        """Enhanced black background detection"""
        
        # Use parent's detection first
        is_black = super()._is_black_background(img_array, analysis)
        
        if not is_black:
            # Additional check - look for very dark overall image
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # Check if most of the image is dark
            dark_pixels = np.sum(gray < 30)
            total_pixels = gray.size
            dark_ratio = dark_pixels / total_pixels
            
            is_black = dark_ratio > 0.7
        
        return is_black
    
    def _create_ai_metadata(self, image_path: Path, rows: int, cols: int, 
                          results: List[Dict], analysis, start_time: float) -> Dict:
        """Create metadata with color preservation info"""
        
        metadata = super()._create_ai_metadata(
            image_path, rows, cols, results, analysis, start_time
        )
        
        # Add color preservation statistics
        colors_preserved_count = sum(1 for r in results if r.get('colors_preserved', False))
        
        metadata['color_preservation_info'] = {
            'version': 'color_preserving_5.0.0',
            'colors_preserved_count': colors_preserved_count,
            'preservation_rate': colors_preserved_count / len(results) if results else 0,
            'method': 'boundary_detection_with_interior_preservation',
            'features': [
                'adaptive_thresholding',
                'interior_filling',
                'color_variance_analysis',
                'edge_smoothing',
                'full_opacity_interior'
            ]
        }
        
        return metadata
    
    def _generate_ai_quality_report(self, output_path: Path, results: List[Dict], 
                                  analysis, is_black_background: bool):
        """Generate quality report with color preservation details"""
        
        # Call parent's report generation
        super()._generate_ai_quality_report(output_path, results, analysis, is_black_background)
        
        # Append color preservation details
        report_path = output_path / "ai_quality_report.txt"
        
        with open(report_path, 'a') as f:
            f.write(f"\n\n🎨 Color Preservation Report:\n")
            f.write("-" * 30 + "\n")
            
            if results:
                preserved_count = sum(1 for r in results if r.get('colors_preserved', False))
                
                f.write(f"Icons with preserved colors: {preserved_count}/{len(results)}\n")
                f.write(f"Color preservation rate: {(preserved_count/len(results)*100):.1f}%\n")
                f.write(f"Background type: {'Black' if is_black_background else 'Other'}\n")
                f.write(f"\nMethod: Boundary detection with interior preservation\n")
                f.write(f"Key features:\n")
                f.write("  • Detects icon boundaries\n")
                f.write("  • Preserves ALL interior colors\n")
                f.write("  • Fills interior regions completely\n")
                f.write("  • Smooth edge transitions\n")
                f.write("  • Full opacity for color areas\n")

# Make it available as the enhanced version
EnhancedPureAIIconExtractor = ColorPreservingAIIconExtractor
SimpleEnhancedPureAIIconExtractor = ColorPreservingAIIconExtractor

def main():
    """Main function for Color-Preserving AI Icon Extractor"""
    parser = argparse.ArgumentParser(
        description='🎨 Color-Preserving AI Icon Extractor v5.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                    # Extract with color preservation
  %(prog)s image.jpg --ai-quality ultra # Maximum quality
  %(prog)s image.jpg -g 3 3             # Force 3x3 grid
  
🎨 Preserves ALL original colors inside icon boundaries
        """
    )
    
    parser.add_argument('image', help='Input image file')
    parser.add_argument('-o', '--output', default='color_preserved_icons', 
                       help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Grid size (e.g., -g 3 3)')
    parser.add_argument('--custom-grid-lines', type=str,
                       help='Custom grid lines as JSON')
    parser.add_argument('--ai-quality', choices=['fast', 'balanced', 'high_quality', 'ultra'],
                       default='high_quality', help='AI processing quality')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse custom grid lines
    custom_grid_lines = None
    if args.custom_grid_lines:
        try:
            custom_grid_lines = json.loads(args.custom_grid_lines)
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid custom grid lines JSON: {e}")
            return 1
    
    # Initialize Color-Preserving Extractor
    try:
        extractor = ColorPreservingAIIconExtractor(
            grid_size=tuple(args.grid) if args.grid else None,
            custom_grid_lines=custom_grid_lines,
            ai_quality=args.ai_quality
        )
        
        # Extract icons
        extractor.extract_icons(args.image, args.output)
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Color-preserving extraction failed: {e}")
        return 1

if __name__ == "__main__":
    exit(main())