#!/usr/bin/env python3
"""
Quick test for AI matting processor
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from PIL import Image
import numpy as np
from portrait_matting_processor import PortraitMattingProcessor
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TEST")

def test_ai_matting(image_path: str):
    """Quick test of AI matting"""
    
    logger.info(f"Testing on: {image_path}")
    
    # Load image
    image = Image.open(image_path)
    logger.info(f"Image size: {image.size}, mode: {image.mode}")
    
    # Create processor
    processor = PortraitMattingProcessor()
    
    # Process with timing
    start_time = time.time()
    
    try:
        result = processor.process_portrait(image)
        
        elapsed = time.time() - start_time
        logger.info(f"Processing completed in {elapsed:.1f} seconds")
        
        # Save result
        output_path = "hair_refinement_output/ai_matting_result.png"
        result.save(output_path)
        logger.info(f"Saved to: {output_path}")
        
        # Quick analysis
        if image.mode == 'RGBA' and result.mode == 'RGBA':
            orig_alpha = np.array(image.split()[3])
            new_alpha = np.array(result.split()[3])
            
            # Count changes
            diff = np.abs(orig_alpha.astype(int) - new_alpha.astype(int))
            changed_pixels = np.sum(diff > 10)
            
            logger.info(f"Modified {changed_pixels:,} pixels")
            logger.info(f"Average change: {np.mean(diff):.1f}")
            
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        # Use default test image
        test_image = "background_cleaner_output/1_original.png"
    else:
        test_image = sys.argv[1]
    
    test_ai_matting(test_image)