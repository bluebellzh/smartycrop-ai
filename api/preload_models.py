#!/usr/bin/env python3
"""
Pre-load rembg models to avoid runtime downloads
"""
import os
from rembg import new_session
import time


def preload_models():
    """Pre-download all required models"""
    print("🚀 Pre-loading AI models for production...")

    models = [
        ("u2net", "Standard model for balanced/fast quality"),
        ("u2net_human_seg", "Human segmentation model for ultra quality"),
    ]

    for model_name, description in models:
        print(f"\n📥 Loading {model_name}: {description}")
        start_time = time.time()

        try:
            # This will download the model if not already cached
            session = new_session(model_name)
            elapsed = time.time() - start_time
            print(f"✅ {model_name} loaded successfully in {elapsed:.1f}s")
        except Exception as e:
            print(f"❌ Failed to load {model_name}: {e}")

    # Check model cache location
    model_path = os.path.expanduser("~/.u2net")
    if os.path.exists(model_path):
        print(f"\n📁 Models cached at: {model_path}")

        # List cached models
        print("📦 Cached models:")
        for item in os.listdir(model_path):
            item_path = os.path.join(model_path, item)
            size_mb = (
                os.path.getsize(item_path) / (1024 * 1024)
                if os.path.isfile(item_path)
                else 0
            )
            print(f"   - {item} ({size_mb:.1f} MB)")

    print("\n✅ Model pre-loading complete!")


if __name__ == "__main__":
    preload_models()
