#!/usr/bin/env python3
"""
Production-Optimized Icon Extractor V3 with Ultra Clean Hair Processing
======================================================================
Enhanced version with integrated ultra-clean hair background removal.
"""
import os
import cv2
import numpy as np
from PIL import Image
import logging
import time
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import onnxruntime as ort
from rembg import remove, new_session

# Import studio enhancer for professional portraits
try:
    from portrait_studio_enhancer import PortraitStudioEnhancer

    STUDIO_ENHANCER_AVAILABLE = True
except ImportError:
    STUDIO_ENHANCER_AVAILABLE = False

# Import optimized ultra clean for hair processing
try:
    from portrait_ultra_clean_optimized import PortraitUltraCleanOptimized

    ULTRA_CLEAN_AVAILABLE = True
except ImportError:
    ULTRA_CLEAN_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PRODUCTION-EXTRACTOR-V3")


class ProductionOptimizedExtractorV3:
    """
    Production-ready extractor with ultra-clean hair processing.
    Integrates optimized hair background removal for portrait mode.
    """

    def __init__(
        self,
        grid_size=None,
        custom_grid_lines=None,
        ai_quality="balanced",
        mode="icon",
        studio_quality=False,
        ultra_clean_hair=False,
    ):
        """Initialize extractor with smart model loading"""
        self.grid_rows = grid_size[0] if grid_size else 3
        self.grid_cols = grid_size[1] if grid_size else 3
        self.custom_grid_lines = custom_grid_lines
        self.ai_quality = ai_quality
        self.mode = mode  # Store processing mode: icon, portrait, or object
        self.studio_quality = (
            studio_quality  # Enable studio-quality enhancement for portraits
        )
        self.ultra_clean_hair = ultra_clean_hair  # Enable ultra-clean hair processing

        # Initialize ONNX session
        self.session = None
        self._init_ai_models_smart()

        # Batch processing settings
        self.batch_size = 8 if ai_quality == "balanced" else 4
        self.max_workers = 4

        logger.info(
            f"✅ Production Extractor V3 initialized: {self.grid_rows}x{self.grid_cols}, quality={ai_quality}, mode={mode}"
        )
        if self.ultra_clean_hair:
            logger.info("🔥 Ultra-clean hair processing enabled")

    def _check_model_exists(self, model_name: str) -> bool:
        """Check if model already exists in cache"""
        model_path = os.path.expanduser(f"~/.u2net/{model_name}.onnx")
        exists = os.path.exists(model_path)
        if exists:
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            logger.info(f"✅ Found cached model: {model_name} ({size_mb:.1f} MB)")
        return exists

    def _init_ai_models_smart(self):
        """Initialize models with smart loading - check cache first"""
        try:
            # Determine which model to use based on mode
            if self.mode == "portrait":
                model_name = "u2net_human_seg"  # Specialized model for portraits
                fallback_model = "u2net"  # Fallback if human_seg not available
                logger.info("Portrait mode: attempting to use u2net_human_seg")
            elif self.mode == "object":
                model_name = "u2net"  # General model for objects
                fallback_model = None
                logger.info("Object mode: using u2net")
            else:  # icon mode
                model_name = (
                    "u2net"
                    if self.ai_quality in ["balanced", "fast"]
                    else "u2net_human_seg"
                )
                fallback_model = "u2net" if model_name == "u2net_human_seg" else None
                logger.info(f"Icon mode: attempting to use {model_name}")

            # Try to load the preferred model
            model_loaded = False

            # Check if model already exists
            if self._check_model_exists(model_name):
                logger.info(f"🚀 Using cached model: {model_name}")
                # Create session without downloading
                try:
                    # Set environment variable to prevent download
                    os.environ["REMBG_NO_DOWNLOAD"] = "1"
                    self.session = new_session(model_name)
                    model_loaded = True
                    del os.environ["REMBG_NO_DOWNLOAD"]
                except Exception as e:
                    logger.warning(f"Failed to load cached model {model_name}: {e}")
                    if "REMBG_NO_DOWNLOAD" in os.environ:
                        del os.environ["REMBG_NO_DOWNLOAD"]

            # If preferred model not loaded, try to download or use fallback
            if not model_loaded:
                logger.info(
                    f"Model {model_name} not in cache, attempting to download..."
                )
                try:
                    self.session = new_session(model_name)
                    model_loaded = True
                    logger.info(f"✅ Successfully loaded model: {model_name}")
                except Exception as e:
                    logger.error(f"Failed to load model {model_name}: {e}")

                    # Try fallback model if available
                    if fallback_model and fallback_model != model_name:
                        logger.info(f"Attempting fallback model: {fallback_model}")
                        try:
                            if self._check_model_exists(fallback_model):
                                os.environ["REMBG_NO_DOWNLOAD"] = "1"
                                self.session = new_session(fallback_model)
                                del os.environ["REMBG_NO_DOWNLOAD"]
                            else:
                                self.session = new_session(fallback_model)
                            model_loaded = True
                            logger.info(
                                f"✅ Successfully loaded fallback model: {fallback_model}"
                            )
                        except Exception as e2:
                            logger.error(
                                f"Failed to load fallback model {fallback_model}: {e2}"
                            )

            if not model_loaded:
                logger.warning("⚠️ No AI model available - will use basic extraction")

        except Exception as e:
            logger.error(f"Error initializing AI models: {e}")
            self.session = None

    def process_image(self, input_path: str, output_dir: str) -> Dict[str, Any]:
        """Main processing function"""
        start_time = time.time()

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Load image
        image = cv2.imread(input_path)
        if image is None:
            raise ValueError(f"Could not load image from {input_path}")

        height, width = image.shape[:2]

        # Calculate grid
        grid_info = self._calculate_grid(width, height)

        # Process based on grid size
        if self.grid_rows * self.grid_cols <= 25:  # Batch processing for smaller grids
            all_icons = self._extract_icons_batch(image, grid_info, output_dir)
        else:  # Parallel processing for larger grids
            all_icons = self._extract_icons_parallel(image, grid_info, output_dir)

        # Calculate statistics
        processing_time = time.time() - start_time
        successful_icons = [i for i in all_icons if i["success"]]

        return {
            "total_icons": len(all_icons),
            "successful": len(successful_icons),
            "failed": len(all_icons) - len(successful_icons),
            "processing_time": processing_time,
            "icons_per_second": len(all_icons) / processing_time
            if processing_time > 0
            else 0,
            "quality_stats": {
                "min_score": min([i.get("quality_score", 0) for i in successful_icons])
                if successful_icons
                else 0,
                "max_score": max([i.get("quality_score", 0) for i in successful_icons])
                if successful_icons
                else 0,
                "avg_score": sum([i.get("quality_score", 0) for i in successful_icons])
                / len(successful_icons)
                if successful_icons
                else 0,
                "confidence_scores": [
                    i.get("quality_score", 0) for i in successful_icons
                ],
                "processing_times": [
                    i.get("processing_time", 0) for i in successful_icons
                ],
            },
            "icons": all_icons,
        }

    def _calculate_grid(self, width: int, height: int) -> Dict[str, Any]:
        """Calculate grid boundaries"""
        boundaries = []

        if self.custom_grid_lines:
            logger.debug(
                f"Custom grid lines data: {self.custom_grid_lines} (type: {type(self.custom_grid_lines)})"
            )

            # Convert percentage-based grid lines to pixel coordinates
            horizontal_positions = [0]  # Always start at 0
            for line in self.custom_grid_lines.get("horizontal", []):
                position = line["position"] if isinstance(line, dict) else line
                pixel_pos = int(height * position / 100.0)
                horizontal_positions.append(pixel_pos)
            horizontal_positions.append(height)  # Always end at image height

            vertical_positions = [0]  # Always start at 0
            for line in self.custom_grid_lines.get("vertical", []):
                position = line["position"] if isinstance(line, dict) else line
                pixel_pos = int(width * position / 100.0)
                vertical_positions.append(pixel_pos)
            vertical_positions.append(width)  # Always end at image width

            # Sort to ensure correct order
            horizontal_positions = sorted(set(horizontal_positions))
            vertical_positions = sorted(set(vertical_positions))

            # Create boundaries from grid lines
            for row in range(len(horizontal_positions) - 1):
                row_boundaries = []
                for col in range(len(vertical_positions) - 1):
                    x1 = vertical_positions[col]
                    y1 = horizontal_positions[row]
                    x2 = vertical_positions[col + 1]
                    y2 = horizontal_positions[row + 1]
                    row_boundaries.append((x1, y1, x2, y2))
                boundaries.append(row_boundaries)
        else:
            # Calculate regular grid
            cell_width = width // self.grid_cols
            cell_height = height // self.grid_rows

            for row in range(self.grid_rows):
                row_boundaries = []
                for col in range(self.grid_cols):
                    x1 = col * cell_width
                    y1 = row * cell_height
                    x2 = (col + 1) * cell_width if col < self.grid_cols - 1 else width
                    y2 = (row + 1) * cell_height if row < self.grid_rows - 1 else height
                    row_boundaries.append((x1, y1, x2, y2))
                boundaries.append(row_boundaries)

        return {"boundaries": boundaries}

    def _extract_icons_batch(
        self, image: np.ndarray, grid_info: Dict, output_dir: str
    ) -> List[Dict]:
        """Extract icons using batch processing"""
        logger.info(f"🚀 Using batch processing with batch_size={self.batch_size}")

        all_icons = []
        boundaries = grid_info["boundaries"]

        # Prepare all cells
        cells = []
        for row_idx, row_boundaries in enumerate(boundaries):
            for col_idx, (x1, y1, x2, y2) in enumerate(row_boundaries):
                cell = image[y1:y2, x1:x2]
                cells.append({"image": cell, "row": row_idx, "col": col_idx})

        # Process in batches
        for i in range(0, len(cells), self.batch_size):
            batch = cells[i : i + self.batch_size]
            batch_results = self._process_batch(batch, output_dir)
            all_icons.extend(batch_results)

        return all_icons

    def _process_batch(self, batch: List[Dict], output_dir: str) -> List[Dict]:
        """Process a batch of cells"""
        results = []

        for cell_info in batch:
            try:
                # Remove background using rembg
                cell_image = cell_info["image"]
                pil_image = Image.fromarray(cv2.cvtColor(cell_image, cv2.COLOR_BGR2RGB))

                # Use rembg for background removal
                if self.session:
                    result_image = remove(pil_image, session=self.session)
                else:
                    # Fallback to basic extraction
                    logger.warning("No AI model available, using basic extraction")
                    result_image = self._basic_extract(pil_image)

                # Apply portrait enhancements if enabled
                if self.mode == "portrait":
                    # Apply studio enhancement if enabled
                    if self.studio_quality and STUDIO_ENHANCER_AVAILABLE:
                        logger.info("🎬 Applying studio-quality enhancement")
                        try:
                            enhancer = PortraitStudioEnhancer()
                            result_image = enhancer.enhance_portrait(
                                result_image, original_image=pil_image
                            )
                            logger.info("✨ Studio enhancement applied successfully")
                        except Exception as e:
                            logger.error(f"Studio enhancement failed: {e}")
                            # Keep the non-enhanced version

                    # Apply ultra-clean hair processing if enabled
                    elif self.ultra_clean_hair and ULTRA_CLEAN_AVAILABLE:
                        logger.info("⚡ Applying ultra-clean hair processing")
                        try:
                            cleaner = PortraitUltraCleanOptimized()
                            result_image = cleaner.ultra_clean_fast(result_image)
                            logger.info(
                                "✨ Ultra-clean hair processing applied successfully"
                            )
                        except Exception as e:
                            logger.error(f"Ultra-clean hair processing failed: {e}")
                            # Keep the non-cleaned version

                # Calculate quality score
                quality_score = self._calculate_quality_score(result_image)

                # Save the result
                row = cell_info["row"]
                col = cell_info["col"]
                filename = f"ai_icon_r{row+1:02d}_c{col+1:02d}.png"
                icon_path = os.path.join(output_dir, filename)

                # Save with optimization
                result_image.save(icon_path, "PNG", optimize=True)

                # Get file info
                file_size = os.path.getsize(icon_path)
                width, height = result_image.size

                results.append(
                    {
                        "row": row,
                        "col": col,
                        "filename": filename,
                        "path": icon_path,
                        "success": True,
                        "quality_score": quality_score,
                        "file_size": file_size,
                        "dimensions": {"width": width, "height": height},
                        "has_transparency": self._has_transparency(result_image),
                        "processing_time": 0,  # Not measured per icon in batch mode
                    }
                )

            except Exception as e:
                logger.error(
                    f"Error processing cell ({cell_info['row']}, {cell_info['col']}): {e}"
                )
                results.append(
                    {
                        "row": cell_info["row"],
                        "col": cell_info["col"],
                        "filename": f"ai_icon_r{cell_info['row']+1:02d}_c{cell_info['col']+1:02d}.png",
                        "success": False,
                        "error": str(e),
                    }
                )

        return results

    def _extract_icons_parallel(
        self, image: np.ndarray, grid_info: Dict, output_dir: str
    ) -> List[Dict]:
        """Extract icons using parallel processing"""
        logger.info(f"🚀 Using parallel processing with {self.max_workers} workers")

        all_icons = []
        boundaries = grid_info["boundaries"]

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = []

            for row_idx, row_boundaries in enumerate(boundaries):
                for col_idx, (x1, y1, x2, y2) in enumerate(row_boundaries):
                    cell = image[y1:y2, x1:x2]
                    future = executor.submit(
                        self._process_single_icon, cell, row_idx, col_idx, output_dir
                    )
                    futures.append(future)

            # Collect results
            for future in as_completed(futures):
                try:
                    result = future.result()
                    all_icons.append(result)
                except Exception as e:
                    logger.error(f"Error in parallel processing: {e}")

        return all_icons

    def _process_single_icon(
        self, cell: np.ndarray, row: int, col: int, output_dir: str
    ) -> Dict:
        """Process a single icon"""
        try:
            # Convert to PIL
            pil_image = Image.fromarray(cv2.cvtColor(cell, cv2.COLOR_BGR2RGB))

            # Remove background
            if self.session:
                result_image = remove(pil_image, session=self.session)
            else:
                result_image = self._basic_extract(pil_image)

            # Apply portrait enhancements if enabled
            if self.mode == "portrait":
                # Apply studio enhancement if enabled
                if self.studio_quality and STUDIO_ENHANCER_AVAILABLE:
                    try:
                        enhancer = PortraitStudioEnhancer()
                        result_image = enhancer.enhance_portrait(
                            result_image, original_image=pil_image
                        )
                    except Exception as e:
                        logger.error(f"Studio enhancement failed: {e}")

                # Apply ultra-clean hair processing if enabled
                elif self.ultra_clean_hair and ULTRA_CLEAN_AVAILABLE:
                    try:
                        cleaner = PortraitUltraCleanOptimized()
                        result_image = cleaner.ultra_clean_fast(result_image)
                    except Exception as e:
                        logger.error(f"Ultra-clean hair processing failed: {e}")

            # Save icon
            filename = f"ai_icon_r{row+1:02d}_c{col+1:02d}.png"
            icon_path = os.path.join(output_dir, filename)
            result_image.save(icon_path, "PNG", optimize=True)

            # Get file info
            file_size = os.path.getsize(icon_path)
            width, height = result_image.size

            return {
                "row": row,
                "col": col,
                "filename": filename,
                "path": icon_path,
                "success": True,
                "quality_score": self._calculate_quality_score(result_image),
                "file_size": file_size,
                "dimensions": {"width": width, "height": height},
                "has_transparency": self._has_transparency(result_image),
            }

        except Exception as e:
            logger.error(f"Error processing icon ({row}, {col}): {e}")
            return {
                "row": row,
                "col": col,
                "filename": f"ai_icon_r{row+1:02d}_c{col+1:02d}.png",
                "success": False,
                "error": str(e),
            }

    def _basic_extract(self, image: Image.Image) -> Image.Image:
        """Basic extraction fallback"""
        # Convert to RGBA if not already
        if image.mode != "RGBA":
            image = image.convert("RGBA")

        # Simple white background removal
        data = image.getdata()
        new_data = []

        for item in data:
            # Remove white/light backgrounds
            if item[0] > 240 and item[1] > 240 and item[2] > 240:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)

        image.putdata(new_data)
        return image

    def _calculate_quality_score(self, image: Image.Image) -> float:
        """Calculate quality score for extracted icon"""
        # Convert to numpy array
        img_array = np.array(image)

        # Check if image has alpha channel
        if img_array.shape[2] != 4:
            return 0.0

        alpha = img_array[:, :, 3]

        # Calculate metrics
        # 1. Transparency ratio (how much of the image is transparent)
        transparent_pixels = np.sum(alpha < 128)
        total_pixels = alpha.size
        transparency_ratio = transparent_pixels / total_pixels

        # 2. Edge quality (smoothness of alpha edges)
        edges = cv2.Canny(alpha, 50, 150)
        edge_pixels = np.sum(edges > 0)
        edge_quality = 1.0 - (edge_pixels / total_pixels)  # Lower edge count = smoother

        # 3. Alpha channel variance (indicates clean extraction)
        alpha_variance = np.var(alpha[alpha > 0] if np.any(alpha > 0) else [0])
        variance_score = min(alpha_variance / 10000, 1.0)  # Normalize

        # Combine scores
        quality_score = (
            transparency_ratio * 0.3 + edge_quality * 0.4 + variance_score * 0.3
        )

        return round(quality_score, 3)

    def _has_transparency(self, image: Image.Image) -> bool:
        """Check if image has actual transparency"""
        if image.mode != "RGBA":
            return False

        # Check if any pixel has alpha < 255
        extrema = image.getextrema()
        return extrema[3][0] < 255  # Min alpha value < 255


def main():
    """Test the extractor with portrait mode"""
    import sys

    if len(sys.argv) < 2:
        print(
            "Usage: python production_optimized_extractor_v3.py <image_path> [output_dir]"
        )
        sys.exit(1)

    input_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output_v3_icons"

    # Create extractor with portrait mode and ultra-clean hair
    extractor = ProductionOptimizedExtractorV3(
        grid_size=(1, 1),  # Single portrait
        mode="portrait",
        ai_quality="balanced",
        ultra_clean_hair=True,  # Enable ultra-clean hair processing
    )

    # Process image
    try:
        results = extractor.process_image(input_path, output_dir)

        print("\n✅ Processing complete!")
        print(f"Total icons: {results['total_icons']}")
        print(f"Successful: {results['successful']}")
        print(f"Processing time: {results['processing_time']:.2f}s")
        print(f"Icons per second: {results['icons_per_second']:.2f}")

        if results["successful"] > 0:
            print(f"\nQuality stats:")
            print(f"  Average score: {results['quality_stats']['avg_score']:.3f}")
            print(f"  Min score: {results['quality_stats']['min_score']:.3f}")
            print(f"  Max score: {results['quality_stats']['max_score']:.3f}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
