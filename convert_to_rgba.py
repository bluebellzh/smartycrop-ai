#!/usr/bin/env python3
"""Convert portrait image to RGBA format"""
from PIL import Image

# Load the original portrait
img = Image.open("portrait_test.png")
print(f"Original mode: {img.mode}")

# Convert to RGBA if needed
if img.mode != 'RGBA':
    if img.mode == 'RGB':
        # Add alpha channel
        img = img.convert('RGBA')
    else:
        # Convert to RGBA
        img = img.convert('RGBA')

# Save as RGBA
img.save("portrait_test_rgba.png")
print(f"Saved as RGBA: portrait_test_rgba.png, mode: {img.mode}")

# Also check if we have the processed image from the first screenshot
# This should already have transparency
import os
if os.path.exists("portrait_cleaned_aggressive.png"):
    processed = Image.open("portrait_cleaned_aggressive.png")
    print(f"\nProcessed image mode: {processed.mode}")
    if processed.mode == 'RGBA':
        processed.save("portrait_processed_rgba.png")
        print("Saved processed image as: portrait_processed_rgba.png")