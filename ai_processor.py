#!/usr/bin/env python3
"""
AI Processing Module for Icon Extractor Pro
Handles portrait removal, object segmentation, and background replacement
"""
import os
import json
import logging
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import AI libraries
try:
    from rembg import remove, new_session
    REMBG_AVAILABLE = True
    logger.info("✅ rembg is available for AI processing")
except ImportError as e:
    REMBG_AVAILABLE = False
    logger.warning("⚠️ rembg not available - install with: pip install rembg")
    logger.debug(f"Import error: {e}")
except Exception as e:
    # Handle LZMA or other issues
    REMBG_AVAILABLE = False
    if "_lzma" in str(e):
        logger.warning("⚠️ LZMA module issue detected. Models will download on first use.")
        logger.warning("   To fix: brew install xz && pyenv install 3.10.9 --force")
    else:
        logger.warning(f"⚠️ rembg initialization error: {e}")

class AIProcessor:
    """Handles AI-powered image processing"""
    
    def __init__(self):
        self.sessions = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize AI models for different processing modes"""
        if REMBG_AVAILABLE:
            try:
                # Initialize different models for different purposes
                # u2net: General purpose, good for objects
                self.sessions['u2net'] = new_session('u2net')
                logger.info("✅ Loaded u2net model for object segmentation")
                
                # u2netp: Lighter version, good for portraits
                self.sessions['u2netp'] = new_session('u2netp')
                logger.info("✅ Loaded u2netp model for portrait removal")
                
                # u2net_human_seg: Specifically trained for humans
                self.sessions['u2net_human_seg'] = new_session('u2net_human_seg')
                logger.info("✅ Loaded u2net_human_seg model for portrait processing")
            except Exception as e:
                logger.error(f"Failed to initialize AI models: {e}")
                logger.info("Models will be downloaded on first use")
    
    def process_portrait(self, input_path: Path, output_path: Path) -> dict:
        """Remove background from portrait images"""
        logger.info(f"Processing portrait: {input_path}")
        
        try:
            # Open image
            img = Image.open(input_path)
            original_size = img.size
            
            if REMBG_AVAILABLE:
                # Use human segmentation model for portraits
                session = self.sessions.get('u2net_human_seg')
                if session:
                    img_no_bg = remove(img, session=session)
                else:
                    # Fallback to default model
                    img_no_bg = remove(img, model_name='u2net_human_seg')
                
                # Save result
                output_path.mkdir(parents=True, exist_ok=True)
                output_file = output_path / "portrait_removed.png"
                img_no_bg.save(output_file, 'PNG')
                
                # Create metadata
                metadata = {
                    "mode": "portrait",
                    "model": "u2net_human_seg",
                    "input_size": list(original_size),
                    "output_size": list(img_no_bg.size),
                    "output_file": output_file.name,
                    "ai_processing": True
                }
                
                logger.info(f"✅ Portrait processing completed: {output_file}")
            else:
                # Fallback to simple processing
                metadata = self._fallback_portrait_processing(img, output_path)
            
            # Save metadata
            with open(output_path / "metadata.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Portrait processing failed: {e}")
            raise
    
    def process_object(self, input_path: Path, output_path: Path) -> dict:
        """Segment objects from images"""
        logger.info(f"Processing object segmentation: {input_path}")
        
        try:
            # Open image
            img = Image.open(input_path)
            original_size = img.size
            
            if REMBG_AVAILABLE:
                # Use general purpose model for objects
                session = self.sessions.get('u2net')
                if session:
                    img_no_bg = remove(img, session=session)
                else:
                    # Fallback to default model
                    img_no_bg = remove(img, model_name='u2net')
                
                # Save result
                output_path.mkdir(parents=True, exist_ok=True)
                output_file = output_path / "object_segmented.png"
                img_no_bg.save(output_file, 'PNG')
                
                # Create metadata
                metadata = {
                    "mode": "object",
                    "model": "u2net",
                    "input_size": list(original_size),
                    "output_size": list(img_no_bg.size),
                    "output_file": output_file.name,
                    "ai_processing": True
                }
                
                logger.info(f"✅ Object segmentation completed: {output_file}")
            else:
                # Fallback to simple processing
                metadata = self._fallback_object_processing(img, output_path)
            
            # Save metadata
            with open(output_path / "metadata.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Object segmentation failed: {e}")
            raise
    
    def process_background_replacement(self, input_path: Path, output_path: Path, 
                                     bg_color: str = "#FFFFFF") -> dict:
        """Replace background with specified color"""
        logger.info(f"Processing background replacement: {input_path} with color {bg_color}")
        
        try:
            # Open image
            img = Image.open(input_path)
            original_size = img.size
            
            if REMBG_AVAILABLE:
                # Remove background first
                session = self.sessions.get('u2net')
                if session:
                    img_no_bg = remove(img, session=session)
                else:
                    img_no_bg = remove(img)
                
                # Create new background with specified color
                # Handle both hex and rgb formats
                if bg_color.startswith('#'):
                    # Convert hex to RGB
                    bg_color_rgb = tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5))
                elif bg_color.startswith('rgb'):
                    # Parse rgb(r,g,b) format
                    import re
                    matches = re.findall(r'\d+', bg_color)
                    bg_color_rgb = tuple(int(x) for x in matches[:3])
                else:
                    # Default to white
                    bg_color_rgb = (255, 255, 255)
                
                # Create new image with background color
                new_img = Image.new('RGBA', original_size, bg_color_rgb + (255,))
                
                # Paste the no-background image on top
                new_img.paste(img_no_bg, (0, 0), img_no_bg)
                
                # Convert to RGB for saving as JPEG/PNG
                if new_img.mode == 'RGBA':
                    rgb_img = Image.new('RGB', new_img.size, bg_color_rgb)
                    rgb_img.paste(new_img, (0, 0), new_img)
                    new_img = rgb_img
                
                # Save result
                output_path.mkdir(parents=True, exist_ok=True)
                output_file = output_path / "background_replaced.png"
                new_img.save(output_file, 'PNG')
                
                # Create metadata
                metadata = {
                    "mode": "background",
                    "model": "u2net",
                    "background_color": bg_color,
                    "background_rgb": list(bg_color_rgb),
                    "input_size": list(original_size),
                    "output_size": list(new_img.size),
                    "output_file": output_file.name,
                    "ai_processing": True
                }
                
                logger.info(f"✅ Background replacement completed: {output_file}")
            else:
                # Fallback to simple processing
                metadata = self._fallback_background_processing(img, output_path, bg_color)
            
            # Save metadata
            with open(output_path / "metadata.json", "w") as f:
                json.dump(metadata, f, indent=2)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Background replacement failed: {e}")
            raise
    
    def _fallback_portrait_processing(self, img: Image.Image, output_path: Path) -> dict:
        """Simple fallback for portrait processing when AI not available"""
        from PIL import ImageDraw
        
        # Convert to RGBA
        img = img.convert("RGBA")
        
        # Create a simple oval mask (center of image)
        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        
        # Draw oval in center
        width, height = img.size
        margin_x = width // 4
        margin_y = height // 6
        draw.ellipse([margin_x, margin_y, width - margin_x, height - margin_y], fill=255)
        
        # Apply mask
        img.putalpha(mask)
        
        # Save
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / "portrait_removed.png"
        img.save(output_file, 'PNG')
        
        return {
            "mode": "portrait",
            "model": "fallback_oval",
            "input_size": list(img.size),
            "output_file": output_file.name,
            "ai_processing": False,
            "note": "AI not available - using simple mask"
        }
    
    def _fallback_object_processing(self, img: Image.Image, output_path: Path) -> dict:
        """Simple fallback for object processing when AI not available"""
        from PIL import ImageDraw
        
        # Convert to RGBA
        img = img.convert("RGBA")
        
        # Create a simple rectangular mask (center of image)
        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        
        # Draw rectangle in center
        width, height = img.size
        margin = min(width, height) // 3
        draw.rectangle([margin, margin, width - margin, height - margin], fill=255)
        
        # Apply mask
        img.putalpha(mask)
        
        # Save
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / "object_segmented.png"
        img.save(output_file, 'PNG')
        
        return {
            "mode": "object",
            "model": "fallback_rectangle",
            "input_size": list(img.size),
            "output_file": output_file.name,
            "ai_processing": False,
            "note": "AI not available - using simple mask"
        }
    
    def _fallback_background_processing(self, img: Image.Image, output_path: Path, 
                                      bg_color: str) -> dict:
        """Simple fallback for background replacement when AI not available"""
        from PIL import ImageDraw
        
        # Parse background color
        if bg_color.startswith('#'):
            bg_color_rgb = tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5))
        else:
            bg_color_rgb = (255, 255, 255)
        
        # Create new image with background
        new_img = Image.new('RGB', img.size, bg_color_rgb)
        
        # Create simple oval mask
        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        
        width, height = img.size
        margin_x = width // 4
        margin_y = height // 6
        draw.ellipse([margin_x, margin_y, width - margin_x, height - margin_y], fill=255)
        
        # Paste original with mask
        new_img.paste(img, (0, 0), mask)
        
        # Save
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / "background_replaced.png"
        new_img.save(output_file, 'PNG')
        
        return {
            "mode": "background",
            "model": "fallback_oval",
            "background_color": bg_color,
            "background_rgb": list(bg_color_rgb),
            "input_size": list(img.size),
            "output_file": output_file.name,
            "ai_processing": False,
            "note": "AI not available - using simple mask"
        }

# Global processor instance
processor = None

def get_processor() -> AIProcessor:
    """Get or create the global AI processor instance"""
    global processor
    if processor is None:
        processor = AIProcessor()
    return processor

def main():
    """Command line interface for AI processing"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Image Processing")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("-o", "--output", required=True, help="Output directory")
    parser.add_argument("-m", "--mode", required=True, 
                       choices=["portrait", "object", "background"],
                       help="Processing mode")
    parser.add_argument("-b", "--background", default="#FFFFFF",
                       help="Background color for replacement mode")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    # Get processor
    processor = get_processor()
    
    # Process based on mode
    if args.mode == "portrait":
        processor.process_portrait(input_path, output_path)
    elif args.mode == "object":
        processor.process_object(input_path, output_path)
    elif args.mode == "background":
        processor.process_background_replacement(input_path, output_path, args.background)
    
    print(f"✅ Processing completed. Results in: {output_path}")

if __name__ == "__main__":
    main()