#!/usr/bin/env python3
"""
🚀 AI-Powered Icon Extractor
============================
Advanced icon extraction system combining custom grid support with AI background removal.
Integrates seamlessly with the existing icon extractor infrastructure.
"""

import numpy as np
import cv2
from PIL import Image
import json
import argparse
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union

# Try to import AI components
try:
    from ai_background_remover import AdvancedBackgroundRemover, ProcessingQuality, AdvancedBackgroundAnalyzer
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIIconExtractor:
    """AI-powered icon extractor with custom grid support"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None, use_ai=True, ai_quality="balanced"):
        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        self.use_ai = use_ai and AI_AVAILABLE
        
        if self.use_ai:
            try:
                # Check if ONNX is available
                try:
                    import onnxruntime
                    onnx_available = True
                except ImportError:
                    onnx_available = False
                
                if not onnx_available:
                    logger.warning("ONNX Runtime not available, AI models disabled. Using enhanced traditional methods.")
                    self.use_ai = False
                else:
                    quality_map = {
                        "fast": ProcessingQuality.FAST,
                        "balanced": ProcessingQuality.BALANCED,
                        "high_quality": ProcessingQuality.HIGH_QUALITY,
                        "ultra": ProcessingQuality.ULTRA
                    }
                    self.ai_processor = AdvancedBackgroundRemover(quality=quality_map.get(ai_quality, ProcessingQuality.BALANCED))
                    self.analyzer = AdvancedBackgroundAnalyzer()
                    logger.info(f"🤖 AI processing enabled with {ai_quality} quality")
            except Exception as e:
                logger.warning(f"AI initialization failed: {e}, falling back to traditional methods")
                self.use_ai = False
        
        if custom_grid_lines:
            logger.info(f"🔧 Using custom grid lines: {len(custom_grid_lines.get('horizontal', []))}H x {len(custom_grid_lines.get('vertical', []))}V")
    
    def extract_icons(self, image_path: Union[str, Path], output_dir: Union[str, Path] = "ai_extracted_icons") -> Dict:
        """Extract icons using AI-powered background removal"""
        start_time = time.time()
        
        logger.info("🎯 AI-Powered Icon Extractor")
        logger.info("=" * 50)
        
        # Load and analyze image
        image_path = Path(image_path)
        img = Image.open(image_path).convert('RGB')
        img_array = np.array(img)
        h, w = img_array.shape[:2]
        
        logger.info(f"📷 Image: {image_path.name}")
        logger.info(f"📐 Size: {img.size}")
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)
        
        # AI-powered background analysis
        if self.use_ai:
            analysis = self.analyzer.analyze_background(img_array)
            logger.info(f"🔍 Background Analysis:")
            logger.info(f"   Type: {analysis.type.value}")
            logger.info(f"   Confidence: {analysis.confidence:.2f}")
            logger.info(f"   Complexity: {analysis.complexity_score:.2f}")
            logger.info(f"   Recommended: {analysis.recommended_method}")
        else:
            analysis = None
            logger.info("🔍 Using traditional background detection")
        
        # Determine grid configuration
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
            logger.info(f"📊 Custom grid: {rows}x{cols}")
        elif self.grid_size:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Specified grid: {rows}x{cols}")
        else:
            rows, cols = self._auto_detect_grid(img_array)
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Auto-detected grid: {rows}x{cols}")
        
        # Extract icons
        results = []
        total_icons = rows * cols
        
        logger.info(f"🚀 Extracting {total_icons} icons...")
        
        for r in range(rows):
            for c in range(cols):
                icon_result = self._extract_single_icon(
                    img_array, r, c, cell_boundaries, 
                    icons_dir, analysis
                )
                if icon_result:
                    results.append(icon_result)
        
        # Create metadata
        metadata = self._create_metadata(
            image_path, rows, cols, results, analysis, start_time
        )
        
        # Save metadata
        with open(output_path / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Create showcase
        self._create_showcase(output_path, rows, cols)
        
        # Create quality report if AI was used
        if self.use_ai:
            self._create_quality_report(output_path, results, analysis)
        
        total_time = time.time() - start_time
        logger.info(f"✨ Complete! Extracted {len(results)} icons in {total_time:.2f}s")
        
        return metadata
    
    def _calculate_custom_grid(self, h: int, w: int) -> Tuple[int, int, Dict]:
        """Calculate cell boundaries from custom grid lines"""
        horizontal_positions = [0]
        vertical_positions = [0]
        
        # Add custom horizontal lines
        for line in sorted(self.custom_grid_lines.get('horizontal', []), key=lambda x: x['position']):
            pos = int(h * line['position'] / 100)
            horizontal_positions.append(pos)
        horizontal_positions.append(h)
        
        # Add custom vertical lines
        for line in sorted(self.custom_grid_lines.get('vertical', []), key=lambda x: x['position']):
            pos = int(w * line['position'] / 100)
            vertical_positions.append(pos)
        vertical_positions.append(w)
        
        rows = len(horizontal_positions) - 1
        cols = len(vertical_positions) - 1
        
        return rows, cols, {
            'horizontal': horizontal_positions,
            'vertical': vertical_positions
        }
    
    def _calculate_uniform_grid(self, h: int, w: int, rows: int, cols: int) -> Dict:
        """Calculate uniform grid boundaries"""
        cell_h = h // rows
        cell_w = w // cols
        
        horizontal_positions = [i * cell_h for i in range(rows + 1)]
        vertical_positions = [i * cell_w for i in range(cols + 1)]
        
        horizontal_positions[-1] = h  # Ensure last position is exactly image height
        vertical_positions[-1] = w   # Ensure last position is exactly image width
        
        return {
            'horizontal': horizontal_positions,
            'vertical': vertical_positions
        }
    
    def _auto_detect_grid(self, img_array: np.ndarray) -> Tuple[int, int]:
        """Auto-detect grid size from image content"""
        # Simple heuristic based on image aspect ratio and content analysis
        h, w = img_array.shape[:2]
        aspect_ratio = w / h
        
        # Common grid patterns
        if 0.9 <= aspect_ratio <= 1.1:  # Square-ish
            if min(h, w) > 800:
                return (4, 4)
            else:
                return (3, 3)
        elif aspect_ratio > 1.1:  # Wider
            return (3, 4)
        else:  # Taller
            return (4, 3)
    
    def _extract_single_icon(self, img_array: np.ndarray, row: int, col: int, 
                           boundaries: Dict, icons_dir: Path, analysis=None) -> Optional[Dict]:
        """Extract a single icon with AI-powered background removal"""
        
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
            logger.warning(f"Skipping cell ({row+1},{col+1}) - too small: {cell_w}x{cell_h}")
            return None
        
        icon_name = f"icon_r{row+1:02d}_c{col+1:02d}"
        
        try:
            if self.use_ai:
                # AI-powered background removal
                result = self.ai_processor.remove_background(cell_img)
                icon_rgba = result.image
                quality_score = result.quality_score
                method_used = result.method_used
                processing_time = result.processing_time
                
                logger.info(f"🤖 {icon_name}: AI method={method_used}, quality={quality_score:.2f}, time={processing_time:.3f}s")
                
            else:
                # Traditional background removal
                icon_rgba, quality_score = self._traditional_background_removal(cell_img, analysis)
                method_used = "traditional"
                processing_time = 0.0
                
                logger.info(f"🔧 {icon_name}: Traditional method, quality={quality_score:.2f}")
            
            # Save icon
            icon_path = icons_dir / f"{icon_name}.png"
            Image.fromarray(icon_rgba).save(icon_path)
            
            # Calculate icon statistics
            alpha_channel = icon_rgba[:,:,3]
            coverage = np.mean(alpha_channel > 128) if alpha_channel.max() > 0 else 0
            
            return {
                'name': icon_name,
                'position': {'row': int(row), 'col': int(col)},
                'size': {'width': int(cell_w), 'height': int(cell_h)},
                'file': str(icon_path.relative_to(icon_path.parent.parent)),
                'quality_score': float(quality_score),
                'method_used': str(method_used),
                'processing_time': float(processing_time),
                'coverage': float(coverage),
                'cell_bounds': {'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)}
            }
            
        except Exception as e:
            logger.error(f"Failed to extract {icon_name}: {e}")
            return None
    
    def _traditional_background_removal(self, cell_img: np.ndarray, analysis=None) -> Tuple[np.ndarray, float]:
        """Traditional background removal as fallback"""
        # Detect background color from corners
        h, w = cell_img.shape[:2]
        corner_samples = [
            cell_img[0, 0], cell_img[0, -1],
            cell_img[-1, 0], cell_img[-1, -1]
        ]
        
        # Use most common corner color as background
        from collections import Counter
        bg_color = Counter(map(tuple, corner_samples)).most_common(1)[0][0]
        bg_color = np.array(bg_color)
        
        # Create mask
        diff = np.linalg.norm(cell_img - bg_color, axis=2)
        
        # Adaptive threshold based on background analysis
        if analysis and analysis.complexity_score > 0.5:
            threshold = 40
        else:
            threshold = 25
        
        mask = diff > threshold
        
        # Morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Create RGBA
        icon_rgba = np.zeros((h, w, 4), dtype=np.uint8)
        icon_rgba[:,:,:3] = cell_img
        icon_rgba[:,:,3] = mask * 255
        
        # Calculate quality score
        edge_density = np.sum(cv2.Canny(mask * 255, 50, 150) > 0) / mask.size
        coverage = np.mean(mask)
        quality_score = min((edge_density * 2 + coverage) / 2, 1.0)
        
        return icon_rgba, quality_score
    
    def _create_metadata(self, image_path: Path, rows: int, cols: int, 
                        results: List[Dict], analysis, start_time: float) -> Dict:
        """Create comprehensive metadata"""
        metadata = {
            'source': str(image_path.name),
            'extraction_info': {
                'grid': {
                    'rows': int(rows), 
                    'cols': int(cols),
                    'custom_lines_used': bool(self.custom_grid_lines)
                },
                'total_icons': int(len(results)),
                'processing_time': float(time.time() - start_time),
                'ai_enabled': bool(self.use_ai),
                'extraction_method': 'ai_powered' if self.use_ai else 'traditional'
            },
            'quality_metrics': {
                'avg_quality': float(np.mean([r['quality_score'] for r in results])) if results else 0.0,
                'avg_coverage': float(np.mean([r['coverage'] for r in results])) if results else 0.0,
                'successful_extractions': int(len(results)),
                'methods_used': list(set([str(r['method_used']) for r in results]))
            },
            'icons': results
        }
        
        # Add AI analysis if available
        if analysis:
            metadata['background_analysis'] = {
                'type': str(analysis.type.value),
                'confidence': float(analysis.confidence),
                'complexity_score': float(analysis.complexity_score),
                'dominant_colors': [list(map(int, color)) for color in analysis.dominant_colors],
                'recommended_method': str(analysis.recommended_method)
            }
        
        # Add custom grid lines if used
        if self.custom_grid_lines:
            metadata['custom_grid_lines'] = self.custom_grid_lines
        
        return metadata
    
    def _create_showcase(self, output_path: Path, rows: int, cols: int):
        """Create showcase image with extracted icons"""
        icons_dir = output_path / "icons"
        
        # Calculate showcase dimensions
        cell_size = 200  # Display size for each icon
        margin = 10
        showcase_w = cols * cell_size + (cols - 1) * margin
        showcase_h = rows * cell_size + (rows - 1) * margin
        
        # Create showcase canvas
        showcase = Image.new('RGBA', (showcase_w, showcase_h), (255, 255, 255, 0))
        
        for r in range(rows):
            for c in range(cols):
                icon_name = f"icon_r{r+1:02d}_c{c+1:02d}.png"
                icon_path = icons_dir / icon_name
                
                if icon_path.exists():
                    try:
                        # Load and resize icon
                        icon = Image.open(icon_path)
                        
                        # Calculate position in showcase
                        x = c * (cell_size + margin)
                        y = r * (cell_size + margin)
                        
                        # Resize icon to fit cell while maintaining aspect ratio
                        icon.thumbnail((cell_size - 20, cell_size - 20), Image.Resampling.LANCZOS)
                        
                        # Center icon in cell
                        icon_w, icon_h = icon.size
                        paste_x = x + (cell_size - icon_w) // 2
                        paste_y = y + (cell_size - icon_h) // 2
                        
                        # Paste with alpha
                        if icon.mode == 'RGBA':
                            showcase.paste(icon, (paste_x, paste_y), icon)
                        else:
                            showcase.paste(icon, (paste_x, paste_y))
                        
                    except Exception as e:
                        logger.warning(f"Failed to add {icon_name} to showcase: {e}")
        
        # Save showcase
        showcase.save(output_path / "showcase.png")
        logger.info("📸 Created showcase.png")
    
    def _create_quality_report(self, output_path: Path, results: List[Dict], analysis):
        """Create detailed quality report for AI processing"""
        if not results:
            return
        
        # Calculate statistics
        quality_scores = [r['quality_score'] for r in results]
        processing_times = [r['processing_time'] for r in results if r['processing_time'] > 0]
        methods_used = [r['method_used'] for r in results]
        coverages = [r['coverage'] for r in results]
        
        report = {
            'summary': {
                'total_icons': len(results),
                'avg_quality': float(np.mean(quality_scores)),
                'min_quality': float(np.min(quality_scores)),
                'max_quality': float(np.max(quality_scores)),
                'avg_processing_time': float(np.mean(processing_times)) if processing_times else 0,
                'avg_coverage': float(np.mean(coverages))
            },
            'methods_breakdown': {
                method: methods_used.count(method) for method in set(methods_used)
            },
            'quality_distribution': {
                'excellent (>0.9)': sum(1 for q in quality_scores if q > 0.9),
                'good (0.7-0.9)': sum(1 for q in quality_scores if 0.7 <= q <= 0.9),
                'fair (0.5-0.7)': sum(1 for q in quality_scores if 0.5 <= q < 0.7),
                'poor (<0.5)': sum(1 for q in quality_scores if q < 0.5)
            },
            'background_analysis': {
                'type': analysis.type.value if analysis else 'unknown',
                'confidence': analysis.confidence if analysis else 0,
                'complexity': analysis.complexity_score if analysis else 0
            },
            'performance_metrics': {
                'icons_per_second': len(results) / sum(processing_times) if processing_times else 0,
                'avg_time_per_icon': float(np.mean(processing_times)) if processing_times else 0
            }
        }
        
        # Save report
        with open(output_path / "quality_report.json", 'w') as f:
            json.dump(report, f, indent=2)
        
        # Create text summary
        text_report = f"""
🤖 AI-Powered Icon Extraction - Quality Report
============================================

📊 EXTRACTION SUMMARY:
• Total Icons: {report['summary']['total_icons']}
• Average Quality: {report['summary']['avg_quality']:.3f}
• Average Coverage: {report['summary']['avg_coverage']:.3f}
• Processing Speed: {report['performance_metrics']['icons_per_second']:.1f} icons/sec

🎯 QUALITY DISTRIBUTION:
• Excellent (>90%): {report['quality_distribution']['excellent (>0.9)']} icons
• Good (70-90%): {report['quality_distribution']['good (0.7-0.9)']} icons  
• Fair (50-70%): {report['quality_distribution']['fair (0.5-0.7)']} icons
• Poor (<50%): {report['quality_distribution']['poor (<0.5)']} icons

🔍 BACKGROUND ANALYSIS:
• Type: {report['background_analysis']['type']}
• Confidence: {report['background_analysis']['confidence']:.2f}
• Complexity: {report['background_analysis']['complexity']:.2f}

⚡ PERFORMANCE METRICS:
• Average Time per Icon: {report['performance_metrics']['avg_time_per_icon']:.3f}s
• Total Processing Time: {sum(processing_times):.2f}s

🛠️ METHODS USED:
{chr(10).join(f"• {method}: {count} icons" for method, count in report['methods_breakdown'].items())}

Generated by AI-Powered Icon Extractor
"""
        
        with open(output_path / "quality_summary.txt", 'w') as f:
            f.write(text_report)
        
        logger.info("📋 Quality report generated")

def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(
        description="🚀 AI-Powered Icon Extractor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic extraction with AI
  python ai_icon_extractor.py image.jpg -o output/
  
  # Custom grid with AI
  python ai_icon_extractor.py image.jpg -o output/ -g 4 4
  
  # Custom grid lines with AI
  python ai_icon_extractor.py image.jpg -o output/ --custom-grid-lines '{"horizontal":[{"position":25},{"position":75}],"vertical":[{"position":33},{"position":66}]}'
  
  # Traditional method (no AI)
  python ai_icon_extractor.py image.jpg -o output/ --no-ai
  
  # High quality AI processing
  python ai_icon_extractor.py image.jpg -o output/ --ai-quality ultra
        """
    )
    
    parser.add_argument('image', help='Input image path')
    parser.add_argument('-o', '--output', default='ai_extracted_icons', help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'), help='Grid size (rows cols)')
    parser.add_argument('--custom-grid-lines', help='Custom grid lines as JSON string')
    parser.add_argument('--ai-quality', choices=['fast', 'balanced', 'high_quality', 'ultra'], 
                       default='balanced', help='AI processing quality')
    parser.add_argument('--no-ai', action='store_true', help='Disable AI processing')
    parser.add_argument('--analyze-only', action='store_true', help='Only analyze image, don\'t extract')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse custom grid lines
    custom_grid_lines = None
    if args.custom_grid_lines:
        try:
            custom_grid_lines = json.loads(args.custom_grid_lines)
        except json.JSONDecodeError:
            parser.error(f"Invalid custom grid lines JSON: {args.custom_grid_lines}")
    
    # Create extractor
    extractor = AIIconExtractor(
        grid_size=tuple(args.grid) if args.grid else None,
        custom_grid_lines=custom_grid_lines,
        use_ai=not args.no_ai,
        ai_quality=args.ai_quality
    )
    
    # Analysis only mode
    if args.analyze_only:
        if not AI_AVAILABLE:
            print("❌ Analysis mode requires AI dependencies. Install with: pip install -r requirements-ai.txt")
            return
        
        image = np.array(Image.open(args.image).convert('RGB'))
        analysis = extractor.analyzer.analyze_background(image)
        
        print(f"\n🔍 AI Background Analysis for {Path(args.image).name}")
        print("=" * 60)
        print(f"Background Type: {analysis.type.value}")
        print(f"Confidence: {analysis.confidence:.2f}")
        print(f"Complexity Score: {analysis.complexity_score:.2f}")
        print(f"Recommended Method: {analysis.recommended_method}")
        print(f"Dominant Colors: {analysis.dominant_colors[:3]}")
        print(f"\nProcessing Hints:")
        for key, value in analysis.processing_hints.items():
            print(f"  • {key}: {value}")
        return
    
    # Extract icons
    try:
        result = extractor.extract_icons(args.image, args.output)
        
        print(f"\n🎉 Extraction Complete!")
        print(f"📁 Output: {args.output}")
        print(f"📊 Results: {result['extraction_info']['total_icons']} icons extracted")
        print(f"⚡ Time: {result['extraction_info']['processing_time']:.2f}s")
        print(f"🎯 Quality: {result['quality_metrics']['avg_quality']:.2f}")
        
        if result['extraction_info']['ai_enabled']:
            print(f"🤖 AI Methods: {', '.join(result['quality_metrics']['methods_used'])}")
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()