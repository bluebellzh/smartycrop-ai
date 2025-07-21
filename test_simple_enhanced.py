#!/usr/bin/env python3
"""Test the simple enhanced extractor"""

import sys
sys.path.append('api')

from simple_icon_extractor_enhanced import SimpleIconExtractorEnhanced

# Test on a sample image
if len(sys.argv) > 1:
    image_path = sys.argv[1]
else:
    # Try to find a test image
    import os
    for test_img in ['test-image.png', 'test_image.png', 'sample.png']:
        if os.path.exists(test_img):
            image_path = test_img
            break
    else:
        print("Please provide an image path")
        sys.exit(1)

print(f"Testing on: {image_path}")
extractor = SimpleIconExtractorEnhanced()
result = extractor.extract_icons(image_path, "test_simple_output")
print(f"✅ Extracted {result['extraction_info']['total_icons']} icons")
print("Check test_simple_output/ for results")