#!/usr/bin/env python3
"""
Test script to demonstrate improved icon extraction with better edge refinement
"""
import numpy as np
import cv2
from PIL import Image
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_background_remover import (
    AdvancedBackgroundRemover,
    ProcessingQuality,
    AdvancedBackgroundAnalyzer,
)


def test_extraction_quality(image_path: str):
    """Test extraction with different quality settings"""

    # Load image
    img = Image.open(image_path).convert("RGB")
    img_array = np.array(img)

    print(f"Testing extraction on: {image_path}")
    print(f"Image size: {img.size}")

    # Test with current basic approach (simulating PureAIIconExtractor)
    print("\n1. CURRENT APPROACH (Basic):")
    # Simulate basic black background removal
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    corners_brightness = np.mean(
        [
            np.mean(gray[:50, :50]),
            np.mean(gray[:50, -50:]),
            np.mean(gray[-50:, :50]),
            np.mean(gray[-50:, -50:]),
        ]
    )
    print(f"   Corner brightness: {corners_brightness:.1f}")
    print(f"   Black background detected: {corners_brightness < 30}")

    # Test with improved approach
    print("\n2. IMPROVED APPROACH (Advanced):")
    analyzer = AdvancedBackgroundAnalyzer()
    analysis = analyzer.analyze_background(img_array)

    print(f"   Background type: {analysis.type.value}")
    print(f"   Confidence: {analysis.confidence:.2f}")
    print(f"   Complexity: {analysis.complexity_score:.2f}")
    print(f"   Dominant colors: {analysis.dominant_colors[:3]}")

    # Test different quality levels
    for quality in [
        ProcessingQuality.FAST,
        ProcessingQuality.BALANCED,
        ProcessingQuality.HIGH_QUALITY,
        ProcessingQuality.ULTRA,
    ]:
        print(f"\n3. Testing {quality.value.upper()} quality:")

        try:
            remover = AdvancedBackgroundRemover(quality=quality)
            result = remover.remove_background(img_array, custom_analysis=analysis)

            print(f"   Method used: {result.method_used}")
            print(f"   Quality score: {result.quality_score:.3f}")
            print(f"   Edge quality: {result.edge_quality:.3f}")
            print(f"   Confidence: {result.confidence:.3f}")
            print(f"   Processing time: {result.processing_time:.3f}s")

            # Save result for comparison
            output_path = f"test_extraction_{quality.value}.png"
            Image.fromarray(result.image).save(output_path)
            print(f"   Saved to: {output_path}")

        except Exception as e:
            print(f"   ERROR: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_extraction_quality(sys.argv[1])
    else:
        print("Usage: python test_improved_extraction.py <image_path>")
