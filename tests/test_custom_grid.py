#!/usr/bin/env python3
"""
Test custom grid lines functionality
"""

import json
import sys
import importlib.util
from pathlib import Path

# Import the module with hyphens in the name
spec = importlib.util.spec_from_file_location("perfect_icon_extractor", "perfect-icon-extractor.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
PerfectIconExtractor = module.PerfectIconExtractor

# Test with a sample image
test_image = "animal_moods.jpeg"

if not Path(test_image).exists():
    print(f"❌ Test image {test_image} not found")
    exit(1)

# Define custom grid lines (3x3 grid with uneven spacing)
custom_grid_lines = {
    "horizontal": [
        {"id": "h-1", "position": 30},  # 30% from top
        {"id": "h-2", "position": 70}   # 70% from top
    ],
    "vertical": [
        {"id": "v-1", "position": 25},  # 25% from left
        {"id": "v-2", "position": 75}   # 75% from left
    ]
}

print("🧪 Testing custom grid lines extraction")
print("=" * 50)
print(f"📷 Input: {test_image}")
print(f"📏 Custom grid lines: {json.dumps(custom_grid_lines, indent=2)}")

# Create extractor with custom grid lines
extractor = PerfectIconExtractor(
    grid_size=(3, 3),
    custom_grid_lines=custom_grid_lines
)

# Extract icons
output_dir = "test_custom_grid_output"
extractor.extract_icons(test_image, output_dir)

# Check results
metadata_path = Path(output_dir) / "metadata.json"
if metadata_path.exists():
    with open(metadata_path) as f:
        metadata = json.load(f)
    
    print(f"\n✅ Extraction completed!")
    print(f"   Icons extracted: {metadata.get('icons_extracted', 0)}")
    print(f"   Grid method: {metadata.get('extraction_method', 'unknown')}")
    print(f"   Custom lines used: {metadata.get('grid', {}).get('custom_lines_used', False)}")
    
    if 'custom_grid_lines' in metadata:
        print(f"\n📐 Grid lines from metadata:")
        print(json.dumps(metadata['custom_grid_lines'], indent=2))
else:
    print(f"❌ No metadata found at {metadata_path}")