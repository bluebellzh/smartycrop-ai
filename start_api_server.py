#!/usr/bin/env python3
"""
Start API Server with Optimized Processing
==========================================
"""
import os
import sys
import logging
from pathlib import Path

# Setup paths
root_dir = Path(__file__).parent
api_dir = root_dir / "api"
sys.path.insert(0, str(api_dir))

# Set environment variables
os.environ.setdefault("PYTHONPATH", str(api_dir))
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("LOG_LEVEL", "INFO")

logger = logging.getLogger(__name__)

def main():
    """Start the API server"""
    try:
        # Import and start the simplified app
        from app.main_simple import app
        import uvicorn
        
        logger.info("🚀 Starting Optimized Icon Extractor API Server")
        logger.info("🌐 Server URL: http://localhost:8000")
        logger.info("📖 API Docs: http://localhost:8000/docs")
        logger.info("🧪 Test endpoint: http://localhost:8000/api/v1/extractions/test")
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            reload=False  # Disable reload to avoid path issues
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()