#!/usr/bin/env python3
"""
Simple test of production extraction
"""
import sys
sys.path.append('./api')

from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2
from PIL import Image
import os

# Create extractor
extractor = ProductionOptimizedExtractorV2(mode="portrait")

# Extract
result = extractor.extract_icons("portrait_test.png", ".")

# Debug output
print("Result structure:")
print(f"Keys: {result.keys()}")
print(f"Number of icons: {len(result['icons'])}")

if result['icons']:
    icon = result['icons'][0]
    print(f"\nFirst icon details:")
    for key, value in icon.items():
        print(f"  {key}: {value}")
    
    # Check if file exists
    filename = icon['filename']
    print(f"\nChecking for file: {filename}")
    print(f"File exists: {os.path.exists(filename)}")
    
    # List all PNG files in current directory
    print("\nPNG files in current directory:")
    for f in os.listdir('.'):
        if f.endswith('.png'):
            print(f"  {f}")