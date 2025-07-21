#!/usr/bin/env python3
"""
🚀 Simple Enhanced AI Icon Extractor
====================================
Enhanced icon extraction with improved edge processing that works with existing dependencies.
No additional AI model dependencies required.

Version: 4.1.0 (Simple Enhanced)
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
    format='%(asctime)s - SIMPLE-ENHANCED-EXTRACTOR - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SimpleEnhancedPureAIIconExtractor(PureAIIconExtractor):
    """Enhanced version of PureAIIconExtractor with improved edge processing"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="high_quality"):
        """Initialize enhanced extractor"""
        super().__init__(grid_size, custom_grid_lines, ai_quality)
        logger.info("🚀 Simple Enhanced AI Icon Extractor initialized")
        logger.info("✨ Features: Improved edge processing, better black bg handling")
    
    def _extract_single_icon_ai_enhanced(self, img_array: np.ndarray, row: int, col: int, 
                                       boundaries: Dict, icons_dir: Path, analysis, 
                                       is_black_background: bool) -> Optional[Dict]:
        """Extract single icon with enhanced processing"""
        
        # First, call the parent method to get the basic extraction
        result = super()._extract_single_icon_ai_enhanced(
            img_array, row, col, boundaries, icons_dir, analysis, is_black_background
        )
        
        if not result:
            return None
        
        # Apply additional enhancements to the extracted icon
        icon_name = result['name']
        icon_path = icons_dir / f"{icon_name}.png"
        
        try:
            # Load the extracted icon
            icon_img = Image.open(icon_path)
            icon_rgba = np.array(icon_img)
            
            # Apply enhanced post-processing
            if is_black_background or result.get('ai_quality_score', 0) < 0.8:
                icon_rgba = self._apply_simple_enhancements(icon_rgba, is_black_background)
                
                # Save enhanced version
                Image.fromarray(icon_rgba).save(icon_path, optimize=True)
                
                # Update quality metrics
                result['edge_enhanced'] = True
                result['enhancement_applied'] = 'simple_enhanced'
            
        except Exception as e:
            logger.warning(f"Enhancement failed for {icon_name}: {e}")
        
        return result
    
    def _apply_simple_enhancements(self, icon_rgba: np.ndarray, is_black_background: bool) -> np.ndarray:
        """Apply simple but effective enhancements"""
        
        # Extract alpha channel
        alpha = icon_rgba[:,:,3]
        
        # 1. Edge smoothing with bilateral filter
        alpha = cv2.bilateralFilter(alpha, d=5, sigmaColor=50, sigmaSpace=50)
        
        # 2. Enhanced black background cleanup
        if is_black_background:
            # More sophisticated dark pixel removal
            rgb = icon_rgba[:,:,:3]
            
            # Convert to LAB for better color perception
            lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
            l_channel = lab[:,:,0]
            
            # Find truly dark pixels (not just low brightness)
            dark_mask = (l_channel < 30) & (alpha < 200)
            
            # Apply morphological operations to clean edges
            kernel = np.ones((3,3), np.uint8)
            dark_mask = cv2.morphologyEx(dark_mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
            
            # Remove dark pixels from alpha
            alpha[dark_mask > 0] = 0
        
        # 3. Anti-aliasing
        # Apply slight Gaussian blur for smoother edges
        alpha = cv2.GaussianBlur(alpha, (3,3), 0.5)
        
        # 4. Clean up small artifacts
        # Remove tiny disconnected regions
        alpha_binary = (alpha > 50).astype(np.uint8)
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(alpha_binary, connectivity=8)
        
        # Keep only components larger than 1% of image area
        min_area = alpha.shape[0] * alpha.shape[1] * 0.01
        valid_mask = np.zeros_like(alpha_binary)
        
        for i in range(1, num_labels):
            if stats[i, cv2.CC_STAT_AREA] > min_area:
                valid_mask[labels == i] = 1
        
        # Apply the mask with smooth transition
        alpha = alpha * valid_mask
        
        # 5. Final edge refinement
        # Enhance edges while preserving smoothness
        edges = cv2.Canny(alpha, 50, 150)
        edges_dilated = cv2.dilate(edges, np.ones((2,2), np.uint8), iterations=1)
        
        # Boost alpha values near edges
        edge_boost = edges_dilated.astype(np.float32) / 255.0 * 0.3
        alpha_float = alpha.astype(np.float32) / 255.0
        alpha_float = np.minimum(alpha_float + edge_boost, 1.0)
        alpha = (alpha_float * 255).astype(np.uint8)
        
        # Update alpha channel
        icon_rgba[:,:,3] = alpha
        
        return icon_rgba
    
    def _is_black_background(self, img_array: np.ndarray, analysis) -> bool:
        """Enhanced black background detection"""
        
        # First use parent's detection
        is_black = super()._is_black_background(img_array, analysis)
        
        if not is_black:
            # Additional check using HSV
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
            
            # Sample more regions
            h, w = hsv.shape[:2]
            sample_regions = []
            
            # Sample 9 regions (corners, edges, center)
            for y_ratio in [0.1, 0.5, 0.9]:
                for x_ratio in [0.1, 0.5, 0.9]:
                    y_start = int((y_ratio - 0.05) * h)
                    y_end = int((y_ratio + 0.05) * h)
                    x_start = int((x_ratio - 0.05) * w)
                    x_end = int((x_ratio + 0.05) * w)
                    
                    region = hsv[y_start:y_end, x_start:x_end, 2]  # Value channel
                    sample_regions.append(np.mean(region))
            
            # If most regions are dark, it's likely a black background
            dark_regions = sum(1 for brightness in sample_regions if brightness < 40)
            is_black = dark_regions >= 7  # At least 7 out of 9 regions are dark
        
        return is_black
    
    def _ai_detect_grid_enhanced(self, img_array: np.ndarray, analysis, is_black_background: bool) -> Tuple[int, int]:
        """Enhanced grid detection"""
        
        h, w = img_array.shape[:2]
        
        # For black backgrounds, use enhanced preprocessing
        if is_black_background:
            # Convert to grayscale
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # Apply CLAHE for better contrast
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # Use adaptive thresholding
            binary = cv2.adaptiveThreshold(
                enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 21, 5
            )
            
            # Find contours to detect icon regions
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by size
            min_area = (h * w) / 100  # At least 1% of image
            valid_contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            if len(valid_contours) >= 4:
                # Try to determine grid from contour positions
                centers = []
                for contour in valid_contours:
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        centers.append((cx, cy))
                
                # Analyze center positions to determine grid
                if centers:
                    x_coords = sorted([c[0] for c in centers])
                    y_coords = sorted([c[1] for c in centers])
                    
                    # Estimate grid size from coordinate clustering
                    cols = self._estimate_grid_dimension(x_coords, w)
                    rows = self._estimate_grid_dimension(y_coords, h)
                    
                    if 2 <= rows <= 8 and 2 <= cols <= 8:
                        logger.info(f"Grid detected from contours: {rows}x{cols}")
                        return rows, cols
        
        # Fall back to parent's detection
        return super()._ai_detect_grid_enhanced(img_array, analysis, is_black_background)
    
    def _estimate_grid_dimension(self, coords: List[int], total_size: int) -> int:
        """Estimate grid dimension from coordinate positions"""
        if len(coords) < 2:
            return 4  # Default
        
        # Calculate gaps between consecutive coordinates
        gaps = []
        for i in range(1, len(coords)):
            gap = coords[i] - coords[i-1]
            if gap > total_size / 20:  # Significant gap
                gaps.append(gap)
        
        if gaps:
            # Estimate cell size from median gap
            median_gap = sorted(gaps)[len(gaps)//2]
            estimated_cells = int(total_size / median_gap) + 1
            return max(2, min(8, estimated_cells))
        
        # Estimate from total number of coordinates
        return max(2, min(8, int(np.sqrt(len(coords)))))
    
    def _create_ai_metadata(self, image_path: Path, rows: int, cols: int, 
                          results: List[Dict], analysis, start_time: float) -> Dict:
        """Create metadata with enhancement info"""
        
        metadata = super()._create_ai_metadata(
            image_path, rows, cols, results, analysis, start_time
        )
        
        # Add enhancement statistics
        enhanced_count = sum(1 for r in results if r.get('edge_enhanced', False))
        
        metadata['enhancement_info'] = {
            'version': 'simple_enhanced_4.1.0',
            'enhanced_icons': enhanced_count,
            'enhancement_rate': enhanced_count / len(results) if results else 0,
            'features_applied': [
                'bilateral_filtering',
                'lab_color_space_analysis',
                'connected_component_cleanup',
                'edge_enhancement',
                'anti_aliasing'
            ]
        }
        
        return metadata
    
    def _generate_ai_quality_report(self, output_path: Path, results: List[Dict], 
                                  analysis, is_black_background: bool):
        """Generate quality report with enhancement details"""
        
        # Call parent's report generation
        super()._generate_ai_quality_report(output_path, results, analysis, is_black_background)
        
        # Append enhancement details
        report_path = output_path / "ai_quality_report.txt"
        
        with open(report_path, 'a') as f:
            f.write(f"\n\n📊 Simple Enhancement Details:\n")
            f.write("-" * 30 + "\n")
            
            enhanced_count = sum(1 for r in results if r.get('edge_enhanced', False))
            
            f.write(f"Enhanced icons: {enhanced_count}/{len(results)}\n")
            f.write(f"Enhancement rate: {(enhanced_count/len(results)*100):.1f}%\n")
            f.write(f"Black background handling: {'Applied' if is_black_background else 'Not needed'}\n")
            f.write(f"\nEnhancements applied:\n")
            f.write("  • Bilateral edge filtering\n")
            f.write("  • LAB color space analysis\n")
            f.write("  • Connected component cleanup\n")
            f.write("  • Edge enhancement\n")
            f.write("  • Anti-aliasing\n")

# Make it available as the enhanced version
EnhancedPureAIIconExtractor = SimpleEnhancedPureAIIconExtractor

def main():
    """Main function for Simple Enhanced AI Icon Extractor"""
    parser = argparse.ArgumentParser(
        description='🚀 Simple Enhanced AI Icon Extractor v4.1',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                    # Enhanced AI extraction
  %(prog)s image.jpg --ai-quality ultra # Maximum quality
  %(prog)s image.jpg -g 4 4             # Force 4x4 grid
  
✨ Simple enhancements that work with existing dependencies
        """
    )
    
    parser.add_argument('image', help='Input image file')
    parser.add_argument('-o', '--output', default='simple_enhanced_extracted_icons', 
                       help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Grid size (e.g., -g 4 4)')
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
    
    # Initialize Simple Enhanced Extractor
    try:
        extractor = SimpleEnhancedPureAIIconExtractor(
            grid_size=tuple(args.grid) if args.grid else None,
            custom_grid_lines=custom_grid_lines,
            ai_quality=args.ai_quality
        )
        
        # Extract icons
        extractor.extract_icons(args.image, args.output)
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Simple enhanced extraction failed: {e}")
        return 1

if __name__ == "__main__":
    import os
    exit(main())