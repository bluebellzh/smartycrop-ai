#!/usr/bin/env python3
"""
Start the Optimized API Server
=============================
Runs the FastAPI server with all optimizations enabled.
"""
import os
import sys
import logging
from pathlib import Path

# Add the api directory to Python path
api_dir = Path(__file__).parent / "api"
sys.path.insert(0, str(api_dir))

# Set environment variables for standalone operation
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("SECRET_KEY", "dev-secret-key-for-testing")
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("LOG_LEVEL", "INFO")
os.environ.setdefault("ENABLE_AI_MODELS", "true")
os.environ.setdefault("AI_MODELS_PATH", str(Path(__file__).parent / "models"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Start the optimized API server"""
    try:
        # Import and configure the app
        from app.main import app
        
        logger.info("🚀 Starting Optimized Icon Extractor API")
        logger.info("✅ AI Models: Enabled with optimizations")
        logger.info("✅ Batch Processing: Enabled") 
        logger.info("✅ Intelligent Cache: Enabled")
        logger.info("📡 Server starting on http://localhost:8000")
        logger.info("📖 API Docs: http://localhost:8000/docs")
        
        # Start the server
        import uvicorn
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            reload=True,
            access_log=True
        )
        
    except ImportError as e:
        logger.error(f"❌ Failed to import app: {e}")
        logger.info("💡 Installing missing dependencies...")
        
        # Install missing dependencies
        import subprocess
        dependencies = [
            "fastapi", "uvicorn[standard]", "python-multipart",
            "pydantic", "pydantic-settings", "python-jose[cryptography]",
            "passlib[bcrypt]", "python-dotenv", "structlog", 
            "python-json-logger", "prometheus-client"
        ]
        
        for dep in dependencies:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            except subprocess.CalledProcessError:
                logger.warning(f"⚠️  Failed to install {dep}")
        
        logger.info("🔄 Retrying server start...")
        try:
            from app.main import app
            import uvicorn
            uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
        except Exception as e:
            logger.error(f"❌ Server start failed: {e}")
            
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()