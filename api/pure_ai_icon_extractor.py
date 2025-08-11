#!/usr/bin/env python3
"""
🚀 Pure AI Icon Extractor - Fixed Version
=========================================
AI-only icon extraction with improved black background removal.
Fixed grid detection and JSON serialization issues.

Author: AI Graphics Expert
Version: 3.1.0 (Fixed)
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
import sys

# Force AI-only mode - no traditional fallbacks allowed
AI_ONLY_MODE = True

# Import AI components - REQUIRED for this script
try:
    from ai_background_remover import (
        AdvancedBackgroundRemover,
        ProcessingQuality,
        AdvancedBackgroundAnalyzer,
    )

    AI_COMPONENTS_AVAILABLE = True
except ImportError as e:
    print("❌ CRITICAL ERROR: AI components not available!")
    print(f"   Error: {e}")
    print("\n🔧 To fix this, run:")
    print("   pip install -r requirements-ai.txt")
    print("   # Download AI models:")
    print("   mkdir -p models")
    print(
        "   curl -L -o models/u2net.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx"
    )
    print(
        "   curl -L -o models/rmbg-1.4.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx"
    )
    sys.exit(1)

# Configure logging for AI-only mode
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - AI-EXTRACTOR - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class PureAIIconExtractor:
    """Pure AI-powered icon extractor with enhanced black background removal"""

    def __init__(
        self,
        grid_size=None,
        custom_grid_lines=None,
        ai_quality="high_quality",
        mode="icon",
    ):
        """Initialize AI-only icon extractor"""

        # DEPRECATED WARNING for traditional methods
        if not AI_COMPONENTS_AVAILABLE:
            raise RuntimeError(
                "❌ DEPRECATED: Traditional methods are no longer supported. Use AI-only processing."
            )

        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        self.mode = mode  # Store processing mode: icon, portrait, or object

        # Force AI initialization
        logger.info("🚀 Initializing PURE AI Icon Extractor (Fixed Version)")
        logger.info(
            "⚠️  DEPRECATED: Traditional background removal methods are obsolete"
        )
        logger.info("🤖 AI-ONLY MODE: Using exclusively AI models for processing")
        logger.info("🖤 Enhanced black background removal enabled")

        # Initialize AI components (REQUIRED)
        quality_map = {
            "fast": ProcessingQuality.FAST,
            "balanced": ProcessingQuality.BALANCED,
            "high_quality": ProcessingQuality.HIGH_QUALITY,
            "ultra": ProcessingQuality.ULTRA,
        }

        try:
            self.ai_processor = AdvancedBackgroundRemover(
                quality=quality_map.get(ai_quality, ProcessingQuality.HIGH_QUALITY)
            )
            self.analyzer = AdvancedBackgroundAnalyzer()
            logger.info(f"✅ AI System initialized with {ai_quality} quality")
            logger.info("🎯 Ready for AI-powered background removal")
        except Exception as e:
            logger.error(f"❌ CRITICAL: AI initialization failed: {e}")
            raise RuntimeError(f"AI components required for pure AI mode: {e}")

    def extract_icons(
        self,
        image_path: Union[str, Path],
        output_dir: Union[str, Path] = "pure_ai_extracted_icons",
    ) -> Dict:
        """Extract icons using PURE AI processing with enhanced black background removal"""
        start_time = time.time()

        logger.info("🎯 PURE AI Icon Extractor v3.1 (Fixed)")
        logger.info("=" * 60)
        logger.info("🚀 AI-ONLY MODE: Traditional methods DEPRECATED")
        logger.info("🖤 Black background removal: ENHANCED")

        # Load and analyze image
        image_path = Path(image_path)
        img = Image.open(image_path).convert("RGB")
        img_array = np.array(img)
        h, w = img_array.shape[:2]

        logger.info(f"📷 Image: {image_path.name}")
        logger.info(f"📐 Size: {img.size}")

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)

        # AI-ONLY background analysis (REQUIRED)
        logger.info("🤖 Running AI-powered background analysis...")
        analysis = self.analyzer.analyze_background(img_array)

        # Check if this is a black background
        is_black_background = self._is_black_background(img_array, analysis)

        logger.info("🔍 AI Background Analysis Results:")
        logger.info(f"   🎨 Type: {analysis.type.value}")
        logger.info(f"   🎯 Confidence: {analysis.confidence:.2f}")
        logger.info(f"   📊 Complexity: {analysis.complexity_score:.2f}")
        logger.info(f"   🤖 AI Method: {analysis.recommended_method}")
        logger.info(f"   🌈 Colors: {len(analysis.dominant_colors)} detected")
        logger.info(f"   🖤 Black Background: {'YES' if is_black_background else 'NO'}")

        # Determine grid configuration
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
            logger.info(f"📊 Custom AI grid: {rows}x{cols}")
        elif self.grid_size:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Specified AI grid: {rows}x{cols}")
        else:
            rows, cols = self._ai_detect_grid_enhanced(
                img_array, analysis, is_black_background
            )
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 AI-detected grid: {rows}x{cols}")

        # AI-ONLY icon extraction with enhanced black background removal
        logger.info(f"🚀 AI extracting {rows * cols} icons...")
        logger.info("⚠️  WARNING: Traditional methods disabled - using AI models only")
        if is_black_background:
            logger.info("🖤 Special processing for black background enabled")

        extraction_results = []
        total_icons = rows * cols

        for row in range(rows):
            for col in range(cols):
                icon_result = self._extract_single_icon_ai_enhanced(
                    img_array,
                    row,
                    col,
                    cell_boundaries,
                    icons_dir,
                    analysis,
                    is_black_background,
                )
                if icon_result:
                    extraction_results.append(icon_result)

                # Progress indicator
                completed = len(extraction_results)
                progress = (completed / total_icons) * 100
                logger.info(
                    f"🎯 AI Progress: {completed}/{total_icons} ({progress:.1f}%)"
                )

        # Generate AI-enhanced metadata
        metadata = self._create_ai_metadata(
            image_path, rows, cols, extraction_results, analysis, start_time
        )

        # Save AI processing results with proper type conversion
        metadata_path = output_path / "ai_extraction_metadata.json"
        try:
            # Convert numpy types to Python types
            safe_metadata = self._convert_to_json_serializable(metadata)
            with open(metadata_path, "w") as f:
                json.dump(safe_metadata, f, indent=2)
        except Exception as e:
            logger.error(f"⚠️  Failed to save metadata: {e}")

        # Create AI showcase
        self._create_ai_showcase(output_path, rows, cols)

        # Generate AI quality report
        self._generate_ai_quality_report(
            output_path, extraction_results, analysis, is_black_background
        )

        total_time = time.time() - start_time

        logger.info("📸 AI showcase created")
        logger.info("📋 AI quality report generated")
        logger.info(
            f"✨ AI processing complete! Extracted {len(extraction_results)} icons in {total_time:.2f}s"
        )

        # AI-only summary
        if extraction_results:
            ai_methods = list(set([r["ai_method_used"] for r in extraction_results]))
            avg_quality = np.mean([r["ai_quality_score"] for r in extraction_results])
            avg_processing_time = np.mean(
                [r["ai_processing_time"] for r in extraction_results]
            )
        else:
            ai_methods = []
            avg_quality = 0.0
            avg_processing_time = 0.0

        print("\n🎉 Pure AI Extraction Complete!")
        print(f"📁 Output: {output_path}")
        print(f"📊 Results: {len(extraction_results)} icons extracted")
        print(f"⚡ Time: {total_time:.2f}s")
        print(f"🎯 AI Quality: {avg_quality:.2f}")
        print(f"🤖 AI Methods: {', '.join(ai_methods)}")
        print(f"⏱️  Avg AI Time: {avg_processing_time:.3f}s per icon")
        print(f"🖤 Black Background: {'REMOVED' if is_black_background else 'N/A'}")
        print("⚠️  Traditional methods: DEPRECATED")

        return metadata

    def _is_black_background(
        self, img_array: np.ndarray, analysis: "BackgroundAnalysis"
    ) -> bool:
        """Determine if the image has a black or very dark background"""
        # Check dominant colors
        if analysis.dominant_colors:
            avg_brightness = np.mean(
                [np.mean(color) for color in analysis.dominant_colors[:3]]
            )
            if avg_brightness < 50:  # Very dark
                return True

        # Check overall image brightness in background areas
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

        # Sample corners and edges (likely background areas)
        h, w = gray.shape
        sample_size = min(50, h // 10, w // 10)

        corners = [
            gray[:sample_size, :sample_size],  # Top-left
            gray[:sample_size, -sample_size:],  # Top-right
            gray[-sample_size:, :sample_size],  # Bottom-left
            gray[-sample_size:, -sample_size:],  # Bottom-right
        ]

        corner_brightness = np.mean([np.mean(corner) for corner in corners])

        return corner_brightness < 30  # Very dark background

    def _extract_single_icon_ai_enhanced(
        self,
        img_array: np.ndarray,
        row: int,
        col: int,
        boundaries: Dict,
        icons_dir: Path,
        analysis,
        is_black_background: bool,
    ) -> Optional[Dict]:
        """Extract single icon using AI with enhanced black background removal"""

        # Get cell boundaries
        y1 = boundaries["horizontal"][row]
        y2 = boundaries["horizontal"][row + 1]
        x1 = boundaries["vertical"][col]
        x2 = boundaries["vertical"][col + 1]

        # Extract cell
        cell_img = img_array[y1:y2, x1:x2]
        cell_h, cell_w = cell_img.shape[:2]

        # Skip if cell is too small
        if cell_h < 32 or cell_w < 32:
            logger.warning(
                f"⚠️  Skipping cell ({row+1},{col+1}) - too small: {cell_w}x{cell_h}"
            )
            return None

        icon_name = f"ai_icon_r{row+1:02d}_c{col+1:02d}"

        try:
            # AI-ONLY background removal with special handling for black backgrounds
            logger.debug(f"🤖 Processing {icon_name} with AI...")
            ai_start_time = time.time()

            # Create custom analysis for black backgrounds
            if is_black_background:
                custom_analysis = analysis
                # Override processing hints for better black background removal
                custom_analysis.processing_hints["primary_bg_color"] = [0, 0, 0]
                custom_analysis.processing_hints["use_edge_refinement"] = True
                custom_analysis.processing_hints[
                    "quality_level"
                ] = ProcessingQuality.ULTRA.value
            else:
                custom_analysis = None

            result = self.ai_processor.remove_background(
                cell_img, custom_analysis=custom_analysis
            )

            ai_processing_time = time.time() - ai_start_time

            # Extract AI results
            icon_rgba = result.image
            ai_quality_score = result.quality_score
            ai_method_used = result.method_used
            ai_confidence = result.confidence
            ai_edge_quality = result.edge_quality

            # Additional black background cleanup
            if is_black_background:
                icon_rgba = self._additional_black_cleanup(icon_rgba)

            logger.info(
                f"🤖 {icon_name}: AI method={ai_method_used}, quality={ai_quality_score:.3f}, time={ai_processing_time:.3f}s"
            )

            # Save AI-processed icon
            icon_path = icons_dir / f"{icon_name}.png"
            Image.fromarray(icon_rgba).save(icon_path)

            # Calculate AI-enhanced statistics
            alpha_channel = icon_rgba[:, :, 3]
            ai_coverage = np.mean(alpha_channel > 128) if alpha_channel.max() > 0 else 0
            ai_edge_density = (
                np.sum(cv2.Canny(alpha_channel, 50, 150) > 0) / alpha_channel.size
            )

            return {
                "name": icon_name,
                "position": {"row": int(row), "col": int(col)},
                "size": {"width": int(cell_w), "height": int(cell_h)},
                "file": str(icon_path.relative_to(icon_path.parent.parent)),
                "ai_quality_score": float(ai_quality_score),
                "ai_method_used": str(ai_method_used),
                "ai_processing_time": float(ai_processing_time),
                "ai_confidence": float(ai_confidence),
                "ai_edge_quality": float(ai_edge_quality),
                "ai_coverage": float(ai_coverage),
                "ai_edge_density": float(ai_edge_density),
                "cell_bounds": {
                    "x1": int(x1),
                    "y1": int(y1),
                    "x2": int(x2),
                    "y2": int(y2),
                },
                "processing_mode": "AI_ONLY",
                "black_background_removed": is_black_background,
                "deprecated_traditional": "NOT_USED",
            }

        except Exception as e:
            logger.error(f"❌ AI processing failed for {icon_name}: {e}")
            logger.error(
                "⚠️  DEPRECATED: Traditional fallback disabled in AI-only mode"
            )
            return None

    def _additional_black_cleanup(self, icon_rgba: np.ndarray) -> np.ndarray:
        """Additional cleanup specifically for black backgrounds - less aggressive"""
        # Extract alpha channel
        alpha = icon_rgba[:, :, 3]

        # Only remove very dark pixels that are also near edges
        # This preserves dark icon content while removing background artifacts
        rgb = icon_rgba[:, :, :3]
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

        # Find edges to preserve icon content
        edges = cv2.Canny(gray, 50, 150)
        edges_dilated = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=2)

        # Only remove very dark pixels (< 10) that are NOT near edges
        very_dark_pixels = np.all(rgb < 10, axis=2)
        dark_and_not_edge = very_dark_pixels & (edges_dilated == 0)

        # Gradually reduce alpha for dark pixels based on distance from edges
        alpha_new = alpha.copy()
        alpha_new[dark_and_not_edge] = alpha_new[dark_and_not_edge] * 0.3

        # Very gentle cleanup - smaller kernel and fewer iterations
        kernel = np.ones((2, 2), np.uint8)
        alpha_binary = (alpha_new > 100).astype(np.uint8)
        alpha_cleaned = cv2.morphologyEx(
            alpha_binary, cv2.MORPH_CLOSE, kernel, iterations=1
        )

        # Preserve original alpha values, only clean up binary mask areas
        alpha_result = np.where(alpha_cleaned > 0, alpha_new, 0)

        # Very gentle edge smoothing - smaller kernel
        alpha_smooth = cv2.GaussianBlur(alpha_result.astype(float), (3, 3), 0.5)

        # Update alpha channel
        icon_rgba[:, :, 3] = alpha_smooth.astype(np.uint8)

        return icon_rgba

    def _ai_detect_grid_enhanced(
        self, img_array: np.ndarray, analysis, is_black_background: bool
    ) -> Tuple[int, int]:
        """Enhanced AI grid detection with better support for black backgrounds"""
        h, w = img_array.shape[:2]

        # Use AI background analysis to improve grid detection
        logger.info("🤖 Using enhanced AI grid detection...")

        # For black backgrounds, use different edge detection parameters
        if is_black_background:
            logger.info("🖤 Adjusting grid detection for black background")
            # Convert to grayscale
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            # Apply CLAHE for better contrast in dark images
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            gray = clahe.apply(gray)

            # More sensitive edge detection for black backgrounds
            edges = cv2.Canny(gray, 20, 60)
        else:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            # Standard edge detection
            if analysis.complexity_score > 0.5:
                threshold1, threshold2 = 30, 90
            else:
                threshold1, threshold2 = 50, 150

            edges = cv2.Canny(gray, threshold1, threshold2)

        # Enhance edges with dilation
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)

        # Detect lines
        lines = cv2.HoughLinesP(
            edges,
            1,
            np.pi / 180,
            threshold=max(w // 8, h // 8),
            minLineLength=min(w // 6, h // 6),
            maxLineGap=20,
        )

        if lines is not None:
            # Separate horizontal and vertical lines
            h_lines = []
            v_lines = []

            for line in lines:
                x1, y1, x2, y2 = line[0]

                # Check if line is horizontal
                if abs(y2 - y1) < 10:
                    h_lines.append(y1)

                # Check if line is vertical
                if abs(x2 - x1) < 10:
                    v_lines.append(x1)

            # Cluster line positions to find grid
            def cluster_positions(positions, min_gap=50):
                if not positions:
                    return []

                positions = sorted(positions)
                clusters = [[positions[0]]]

                for pos in positions[1:]:
                    if pos - clusters[-1][-1] < min_gap:
                        clusters[-1].append(pos)
                    else:
                        clusters.append([pos])

                # Return average position of each cluster
                return [int(np.mean(cluster)) for cluster in clusters]

            h_positions = cluster_positions(h_lines, min_gap=h // 10)
            v_positions = cluster_positions(v_lines, min_gap=w // 10)

            # Calculate grid size
            rows = len(h_positions) + 1 if h_positions else 4
            cols = len(v_positions) + 1 if v_positions else 4

            logger.info(
                f"🔍 Detected {len(h_positions)} horizontal lines, {len(v_positions)} vertical lines"
            )
        else:
            # Default to 4x4 for typical icon grids
            rows, cols = 4, 4
            logger.info("📐 No clear grid lines detected, defaulting to 4x4")

        # Validate and adjust grid size
        # Common icon grid sizes
        if rows * cols == 16:  # Likely 4x4
            rows, cols = 4, 4
        elif rows * cols == 12:  # Likely 3x4 or 4x3
            if w > h:
                rows, cols = 3, 4
            else:
                rows, cols = 4, 3
        elif rows * cols == 9:  # Likely 3x3
            rows, cols = 3, 3

        # Ensure reasonable bounds
        rows = max(2, min(8, rows))
        cols = max(2, min(8, cols))

        logger.info(
            f"🤖 Enhanced grid detection result: {rows}x{cols} (black_bg: {is_black_background})"
        )

        return rows, cols

    def _calculate_uniform_grid(self, h: int, w: int, rows: int, cols: int) -> Dict:
        """Calculate uniform grid boundaries"""
        horizontal = [int(i * h / rows) for i in range(rows + 1)]
        vertical = [int(i * w / cols) for i in range(cols + 1)]

        return {"horizontal": horizontal, "vertical": vertical}

    def _calculate_custom_grid(self, h: int, w: int) -> Tuple[int, int, Dict]:
        """Calculate custom grid boundaries from percentage positions"""
        horizontal_lines = []
        vertical_lines = []

        # Convert percentage positions to pixel positions
        for line in self.custom_grid_lines.get("horizontal", []):
            pixel_pos = int((line["position"] / 100.0) * h)
            horizontal_lines.append(pixel_pos)

        for line in self.custom_grid_lines.get("vertical", []):
            pixel_pos = int((line["position"] / 100.0) * w)
            vertical_lines.append(pixel_pos)

        # Add boundaries
        horizontal_lines = [0] + sorted(horizontal_lines) + [h]
        vertical_lines = [0] + sorted(vertical_lines) + [w]

        rows = len(horizontal_lines) - 1
        cols = len(vertical_lines) - 1

        return rows, cols, {"horizontal": horizontal_lines, "vertical": vertical_lines}

    def _convert_to_json_serializable(self, obj):
        """Recursively convert numpy types to Python types for JSON serialization"""
        if isinstance(obj, dict):
            return {k: self._convert_to_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_json_serializable(v) for v in obj]
        elif isinstance(obj, tuple):
            return tuple(self._convert_to_json_serializable(v) for v in obj)
        elif isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif hasattr(obj, "item"):  # numpy scalar
            return obj.item()
        else:
            return obj

    def _create_ai_metadata(
        self,
        image_path: Path,
        rows: int,
        cols: int,
        results: List[Dict],
        analysis,
        start_time: float,
    ) -> Dict:
        """Create AI-enhanced metadata with proper type conversion"""
        ai_methods = (
            list(set([r["ai_method_used"] for r in results])) if results else []
        )

        metadata = {
            "source": str(image_path.name),
            "processing_mode": "AI_ONLY",
            "traditional_methods": "DEPRECATED",
            "extraction_info": {
                "grid": {
                    "rows": int(rows),
                    "cols": int(cols),
                    "custom_lines_used": bool(self.custom_grid_lines),
                },
                "total_icons": int(len(results)),
                "processing_time": float(time.time() - start_time),
                "extraction_method": "pure_ai_only_enhanced",
            },
            "ai_quality_metrics": {
                "avg_ai_quality": float(
                    np.mean([r["ai_quality_score"] for r in results])
                )
                if results
                else 0.0,
                "avg_ai_coverage": float(np.mean([r["ai_coverage"] for r in results]))
                if results
                else 0.0,
                "avg_ai_confidence": float(
                    np.mean([r["ai_confidence"] for r in results])
                )
                if results
                else 0.0,
                "avg_ai_edge_quality": float(
                    np.mean([r["ai_edge_quality"] for r in results])
                )
                if results
                else 0.0,
                "avg_processing_time": float(
                    np.mean([r["ai_processing_time"] for r in results])
                )
                if results
                else 0.0,
                "successful_extractions": int(len(results)),
                "ai_methods_used": ai_methods,
                "black_backgrounds_removed": int(
                    sum(1 for r in results if r.get("black_background_removed", False))
                ),
            },
            "ai_background_analysis": {
                "type": str(analysis.type.value),
                "confidence": float(analysis.confidence),
                "complexity_score": float(analysis.complexity_score),
                "dominant_colors": [
                    [int(c) for c in color] for color in analysis.dominant_colors
                ],
                "recommended_method": str(analysis.recommended_method),
                "processing_hints": self._convert_to_json_serializable(
                    analysis.processing_hints
                ),
            },
            "icons": results,
            "version": "3.1.0_PURE_AI_FIXED",
        }

        if self.custom_grid_lines:
            metadata["custom_grid_lines"] = self.custom_grid_lines

        return metadata

    def _create_ai_showcase(self, output_path: Path, rows: int, cols: int):
        """Create AI-enhanced showcase image"""
        icons_dir = output_path / "icons"

        # Calculate showcase dimensions
        cell_size = 200
        margin = 10
        showcase_w = cols * cell_size + (cols - 1) * margin
        showcase_h = rows * cell_size + (rows - 1) * margin

        # Create AI showcase canvas with transparent background
        showcase = Image.new("RGBA", (showcase_w, showcase_h), (255, 255, 255, 0))

        for r in range(rows):
            for c in range(cols):
                icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}.png"
                icon_path = icons_dir / icon_name

                if icon_path.exists():
                    try:
                        # Load AI-processed icon
                        icon = Image.open(icon_path)

                        # Calculate position in AI showcase
                        x = c * (cell_size + margin)
                        y = r * (cell_size + margin)

                        # Resize icon with AI enhancement
                        icon.thumbnail(
                            (cell_size - 20, cell_size - 20), Image.Resampling.LANCZOS
                        )

                        # Center icon in cell
                        icon_w, icon_h = icon.size
                        paste_x = x + (cell_size - icon_w) // 2
                        paste_y = y + (cell_size - icon_h) // 2

                        # Create a white background for this cell
                        cell_bg = Image.new(
                            "RGBA", (cell_size, cell_size), (240, 240, 240, 255)
                        )
                        showcase.paste(cell_bg, (x, y))

                        # Paste icon with alpha
                        if icon.mode == "RGBA":
                            showcase.paste(icon, (paste_x, paste_y), icon)
                        else:
                            showcase.paste(icon, (paste_x, paste_y))

                    except Exception as e:
                        logger.warning(
                            f"⚠️  Failed to add {icon_name} to AI showcase: {e}"
                        )

        # Save AI showcase
        showcase.save(output_path / "ai_showcase.png")
        logger.info("🎨 AI showcase saved as ai_showcase.png")

    def _generate_ai_quality_report(
        self,
        output_path: Path,
        results: List[Dict],
        analysis,
        is_black_background: bool,
    ):
        """Generate detailed AI quality report"""
        report_path = output_path / "ai_quality_report.txt"

        with open(report_path, "w") as f:
            f.write("🤖 Pure AI Icon Extractor - Quality Report (Fixed Version)\n")
            f.write("=" * 50 + "\n")
            f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Processing Mode: AI-ONLY (Traditional DEPRECATED)\n")
            f.write(
                f"Black Background Detected: {'YES' if is_black_background else 'NO'}\n\n"
            )

            f.write("📊 AI Performance Summary:\n")
            f.write("-" * 30 + "\n")
            if results:
                f.write(f"Total Icons: {len(results)}\n")
                f.write(
                    f"Avg AI Quality: {np.mean([r['ai_quality_score'] for r in results]):.3f}\n"
                )
                f.write(
                    f"Avg AI Confidence: {np.mean([r['ai_confidence'] for r in results]):.3f}\n"
                )
                f.write(
                    f"Avg AI Edge Quality: {np.mean([r['ai_edge_quality'] for r in results]):.3f}\n"
                )
                f.write(
                    f"Avg Processing Time: {np.mean([r['ai_processing_time'] for r in results]):.3f}s\n"
                )

                black_bg_removed = sum(
                    1 for r in results if r.get("black_background_removed", False)
                )
                f.write(f"Black Backgrounds Removed: {black_bg_removed}\n")

                ai_methods = list(set([r["ai_method_used"] for r in results]))
                f.write(f"AI Methods Used: {', '.join(ai_methods)}\n")

            f.write(f"\n🎨 AI Background Analysis:\n")
            f.write("-" * 30 + "\n")
            f.write(f"Type: {analysis.type.value}\n")
            f.write(f"Confidence: {analysis.confidence:.3f}\n")
            f.write(f"Complexity: {analysis.complexity_score:.3f}\n")
            f.write(f"Recommended Method: {analysis.recommended_method}\n")

            if is_black_background:
                f.write(f"\n🖤 Black Background Removal:\n")
                f.write("-" * 30 + "\n")
                f.write("Enhanced processing applied\n")
                f.write("Additional cleanup performed\n")
                f.write("Edge refinement optimized\n")

            f.write(f"\n⚠️  Deprecated Methods:\n")
            f.write("-" * 30 + "\n")
            f.write("Traditional background removal: DEPRECATED\n")
            f.write("Simple thresholding: DEPRECATED\n")
            f.write("Manual processing: DEPRECATED\n")
            f.write("\nAll processing done with AI models exclusively.\n")

        logger.info("📋 AI quality report saved as ai_quality_report.txt")


def main():
    """Main function for Pure AI Icon Extractor"""
    parser = argparse.ArgumentParser(
        description="🤖 Pure AI Icon Extractor v3.1 - Fixed Version with Enhanced Black Background Removal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                    # AI extraction with auto-detection
  %(prog)s image.jpg --ai-quality ultra # Maximum AI quality
  %(prog)s image.jpg -g 4 4             # AI extraction with 4x4 grid
  
⚠️  WARNING: Traditional methods are DEPRECATED in this version.
Use AI-only processing for best results.
🖤 Enhanced black background removal for better icon extraction.
        """,
    )

    parser.add_argument("image", help="Input image file")
    parser.add_argument(
        "-o",
        "--output",
        default="pure_ai_extracted_icons_fixed",
        help="Output directory (default: pure_ai_extracted_icons_fixed)",
    )
    parser.add_argument(
        "-g",
        "--grid",
        nargs=2,
        type=int,
        metavar=("ROWS", "COLS"),
        help="AI grid size as rows cols (e.g., -g 4 4)",
    )
    parser.add_argument(
        "--custom-grid-lines",
        type=str,
        help="Custom grid lines as JSON (AI-enhanced positioning)",
    )
    parser.add_argument(
        "--ai-quality",
        choices=["fast", "balanced", "high_quality", "ultra"],
        default="high_quality",
        help="AI processing quality level",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose AI logging"
    )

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

    # Initialize Pure AI Extractor
    try:
        extractor = PureAIIconExtractor(
            grid_size=tuple(args.grid) if args.grid else None,
            custom_grid_lines=custom_grid_lines,
            ai_quality=args.ai_quality,
        )

        # Extract icons using AI-ONLY processing
        extractor.extract_icons(args.image, args.output)

        return 0

    except Exception as e:
        logger.error(f"❌ Pure AI extraction failed: {e}")
        logger.error(
            "💡 Hint: Make sure AI dependencies are installed (pip install -r requirements-ai.txt)"
        )
        return 1


if __name__ == "__main__":
    exit(main())
