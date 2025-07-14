#!/usr/bin/env python3
"""Update the perfect icon extractor with improved background detection"""

import shutil

# Backup current version
shutil.copy("perfect-icon-extractor.py", "perfect-icon-extractor-backup.py")

# Read the improved version
with open("improved_background_detection.py", "r") as f:
    improved_code = f.read()

# Modify it to match the perfect-icon-extractor interface
improved_code = improved_code.replace("ImprovedIconExtractor", "PerfectIconExtractor")
improved_code = improved_code.replace("improved_icons", "perfect_icons")
improved_code = improved_code.replace("🎯 Improved Icon Extractor", "🎯 Perfect Icon Extractor")

# Add the missing imports from the original
imports_to_add = """from scipy import ndimage, signal
from sklearn.cluster import DBSCAN"""

# Insert after cv2 import
improved_code = improved_code.replace("import cv2", f"import cv2\n{imports_to_add}")

# Write the updated version
with open("perfect-icon-extractor.py", "w") as f:
    f.write(improved_code)

print("✅ Updated perfect-icon-extractor.py with improved background detection")
print("📁 Backup saved as perfect-icon-extractor-backup.py")