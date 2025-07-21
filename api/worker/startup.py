#!/usr/bin/env python3
"""
Worker Startup Script - Pre-load Models
=======================================
Run this when the worker starts to pre-load models into cache.
"""
import os
import time
import logging
from rembg import new_session

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("WORKER-STARTUP")


def check_and_load_models():
    """Check and pre-load required models"""
    logger.info("🚀 Worker startup: Checking AI models...")
    
    models = ["u2net", "u2net_human_seg"]
    model_dir = os.path.expanduser("~/.u2net")
    
    # Check existing models
    if os.path.exists(model_dir):
        logger.info(f"📁 Model directory exists: {model_dir}")
        existing_files = os.listdir(model_dir)
        logger.info(f"📦 Found {len(existing_files)} files in model directory")
        
        for file in existing_files:
            file_path = os.path.join(model_dir, file)
            if os.path.isfile(file_path):
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                logger.info(f"  - {file} ({size_mb:.1f} MB)")
    
    # Pre-load models to ensure they're in memory
    for model_name in models:
        model_path = os.path.join(model_dir, f"{model_name}.onnx")
        
        if os.path.exists(model_path):
            logger.info(f"✅ Model already cached: {model_name}")
            # Still create a session to warm up the model
            try:
                start = time.time()
                session = new_session(model_name)
                elapsed = time.time() - start
                logger.info(f"   Warmed up in {elapsed:.2f}s")
            except Exception as e:
                logger.warning(f"   Failed to warm up: {e}")
        else:
            logger.info(f"📥 Downloading model: {model_name}")
            try:
                start = time.time()
                session = new_session(model_name)
                elapsed = time.time() - start
                logger.info(f"✅ Downloaded and loaded in {elapsed:.2f}s")
            except Exception as e:
                logger.error(f"❌ Failed to download {model_name}: {e}")
    
    logger.info("✅ Worker startup complete - models ready!")


if __name__ == "__main__":
    check_and_load_models()