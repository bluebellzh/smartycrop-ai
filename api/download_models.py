#!/usr/bin/env python3
"""
Download AI models during Docker build
"""
import os
from rembg import new_session

print("Pre-downloading AI models during build...")
print("Model cache directory:", os.path.expanduser("~/.u2net"))

# Download models
try:
    session1 = new_session("u2net")
    print("✅ u2net model cached")
except Exception as e:
    print(f"⚠️  Failed to download u2net: {e}")

try:
    session2 = new_session("u2net_human_seg")
    print("✅ u2net_human_seg model cached")
except Exception as e:
    print(f"⚠️  Failed to download u2net_human_seg: {e}")

# List cached files
model_dir = os.path.expanduser("~/.u2net")
if os.path.exists(model_dir):
    files = os.listdir(model_dir)
    print(f"Cached {len(files)} model files:")
    for f in files:
        path = os.path.join(model_dir, f)
        if os.path.isfile(path):
            size = os.path.getsize(path) / (1024 * 1024)
            print(f"  - {f} ({size:.1f} MB)")
else:
    print("⚠️  Model directory not found")
