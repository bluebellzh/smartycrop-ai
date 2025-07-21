"""
Wrapper to adapt OptimizedIconExtractor to work with existing worker interface
"""
import asyncio
import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
import cv2
from PIL import Image

from app.services.optimized_icon_extractor import OptimizedIconExtractor

logger = logging.getLogger(__name__)


class OptimizedIconExtractorWrapper:
    """
    Wrapper that adapts the async OptimizedIconExtractor to work with
    the sync worker interface and expected parameters
    """
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="ultra"):
        """Initialize with compatibility parameters"""
        self.grid_rows = grid_size[0] if grid_size else 3
        self.grid_cols = grid_size[1] if grid_size else 3
        self.custom_grid_lines = custom_grid_lines
        
        # Map quality levels
        quality_map = {
            "fast": "fast",
            "balanced": "balanced",
            "high_quality": "high_quality",
            "ultra": "ultra"
        }
        self.quality = quality_map.get(ai_quality, "balanced")
        
        # Create the actual optimized extractor
        self.extractor = OptimizedIconExtractor(
            max_workers=4,
            enable_batch_processing=True
        )
    
    def extract_icons(self, image_path: str, output_dir: str) -> Dict[str, Any]:
        """
        Extract icons synchronously (wrapper around async method)
        
        Args:
            image_path: Path to input image
            output_dir: Directory to save output files
            
        Returns:
            Dictionary with extraction results
        """
        # Run async method in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                self._extract_icons_async(image_path, output_dir)
            )
            return result
        finally:
            loop.close()
    
    async def _extract_icons_async(self, image_path: str, output_dir: str) -> Dict[str, Any]:
        """Async extraction using OptimizedIconExtractor"""
        
        # Load image
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Failed to load image from {image_path}")
        
        # Extract using optimized extractor
        options = {
            "grid_rows": self.grid_rows,
            "grid_cols": self.grid_cols,
            "quality": self.quality,
            "output_dir": output_dir
        }
        
        if self.custom_grid_lines:
            options["custom_grid_lines"] = self.custom_grid_lines
        
        # Create a dummy progress callback
        async def progress_callback(progress: int, message: str):
            logger.info(f"Progress: {progress}% - {message}")
        
        result = await self.extractor.extract_icons_parallel(
            image=image,
            output_dir=Path(output_dir),
            grid_rows=self.grid_rows,
            grid_cols=self.grid_cols,
            quality=self.quality,
            progress_callback=progress_callback
        )
        
        # Create metadata file in expected format
        metadata = {
            "source": {
                "width": image.shape[1],
                "height": image.shape[0],
                "channels": image.shape[2]
            },
            "extraction_info": {
                "grid": {
                    "rows": self.grid_rows,
                    "cols": self.grid_cols,
                    "type": "custom" if self.custom_grid_lines else "uniform"
                },
                "total_icons": result.get("icons_extracted", 0),
                "method": "optimized_ai_batch_processing"
            },
            "ai_background_analysis": {
                "method": result.get("ai_model", "unknown"),
                "processing_time": result.get("total_time", 0)
            },
            "icons": []
        }
        
        # Add icon details
        for idx, icon_path in enumerate(result.get("icon_paths", [])):
            if os.path.exists(icon_path):
                row = idx // self.grid_cols
                col = idx % self.grid_cols
                
                # Get file size
                file_size = os.path.getsize(icon_path)
                
                # Get image dimensions
                icon_img = Image.open(icon_path)
                width, height = icon_img.size
                icon_img.close()
                
                metadata["icons"].append({
                    "name": os.path.basename(icon_path),
                    "position": {"row": row + 1, "col": col + 1},
                    "size": [width, height],
                    "file_size": file_size,
                    "ai_quality_score": result.get("quality_scores", {}).get(icon_path, 0.9),
                    "ai_method_used": result.get("ai_model", "optimized_batch")
                })
        
        # Save metadata in expected location
        metadata_path = os.path.join(output_dir, "ai_extraction_metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Also save showcase if available
        if "showcase_path" in result:
            # Copy showcase to expected location
            import shutil
            showcase_dest = os.path.join(output_dir, "ai_showcase.png")
            if os.path.exists(result["showcase_path"]):
                shutil.copy(result["showcase_path"], showcase_dest)
        
        return metadata