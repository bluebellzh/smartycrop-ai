"""
AI Model Management for Icon Extractor
Handles loading and managing AI models for background removal
"""
import os
import asyncio
from typing import Optional, Dict, Any
from pathlib import Path

from app.core.config import get_settings
import structlog

settings = get_settings()
logger = structlog.get_logger(__name__)


class AIModelManager:
    """Manages AI models for background removal and processing"""
    
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.model_loaded = False
        self.rembg_available = False
        
    async def initialize(self):
        """Initialize AI models"""
        if not settings.enable_ai_models:
            logger.info("AI models disabled in configuration")
            return
            
        try:
            # Set up model directory
            model_dir = Path(settings.ai_models_path)
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # Set rembg home directory
            os.environ['REMBG_HOME'] = str(model_dir)
            
            # Try to import rembg
            try:
                from rembg import new_session
                self.rembg_available = True
                logger.info("rembg library available")
            except ImportError:
                logger.warning("rembg library not available, background removal will be simulated")
                return
            
            # Load models
            await self._load_models()
            
        except Exception as e:
            logger.error(f"Failed to initialize AI models: {e}")
            self.rembg_available = False
    
    def initialize_sync(self):
        """Initialize AI models synchronously"""
        if not settings.enable_ai_models:
            logger.info("AI models disabled in configuration")
            return
            
        try:
            # Set up model directory
            model_dir = Path(settings.ai_models_path)
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # Set rembg home directory
            os.environ['REMBG_HOME'] = str(model_dir)
            
            # Try to import rembg
            try:
                from rembg import new_session
                self.rembg_available = True
                logger.info("rembg library available")
            except ImportError:
                logger.warning("rembg library not available, background removal will be simulated")
                return
            
            # Load models synchronously
            self._load_models_sync()
            
        except Exception as e:
            logger.error(f"Failed to initialize AI models: {e}")
            self.rembg_available = False
    
    async def _load_models(self):
        """Load AI models in background"""
        try:
            from rembg import new_session
            
            # Load models in executor to avoid blocking
            loop = asyncio.get_event_loop()
            
            # Load general purpose model
            logger.info(f"Loading general model: {settings.rembg_model}")
            self.models['general'] = await loop.run_in_executor(
                None, 
                lambda: new_session(settings.rembg_model)
            )
            
            # Load portrait model
            logger.info(f"Loading portrait model: {settings.portrait_model}")
            self.models['portrait'] = await loop.run_in_executor(
                None,
                lambda: new_session(settings.portrait_model)
            )
            
            # Load additional models if enabled
            if settings.enable_modnet:
                try:
                    logger.info("Loading ModNet model...")
                    # ModNet would be loaded here if available
                    # For now, we'll use the same rembg models
                    pass
                except Exception as e:
                    logger.warning(f"ModNet not available: {e}")
            
            self.model_loaded = True
            logger.info("AI models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load AI models: {e}")
            self.rembg_available = False
    
    def _load_models_sync(self):
        """Load AI models synchronously"""
        try:
            from rembg import new_session
            
            # Load general purpose model
            logger.info(f"Loading general model: {settings.rembg_model}")
            self.models['general'] = new_session(settings.rembg_model)
            
            # Load portrait model
            logger.info(f"Loading portrait model: {settings.portrait_model}")
            self.models['portrait'] = new_session(settings.portrait_model)
            
            # Load additional models if enabled
            if settings.enable_modnet:
                try:
                    logger.info("Loading ModNet model...")
                    # ModNet would be loaded here if available
                    # For now, we'll use the same rembg models
                    pass
                except Exception as e:
                    logger.warning(f"ModNet not available: {e}")
            
            self.model_loaded = True
            logger.info("AI models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load AI models: {e}")
            self.rembg_available = False
    
    def get_model(self, mode: str) -> Optional[Any]:
        """Get appropriate model for processing mode"""
        if not self.rembg_available or not self.model_loaded:
            return None
            
        if mode == "portrait":
            return self.models.get('portrait')
        else:
            return self.models.get('general')
    
    def is_available(self) -> bool:
        """Check if AI models are available"""
        return self.rembg_available and self.model_loaded
    
    async def remove_background(self, image_data: bytes, mode: str = "general") -> bytes:
        """Remove background using AI models"""
        if not self.is_available():
            raise RuntimeError("AI models not available")
        
        try:
            from rembg import remove
            
            # Get appropriate model
            session = self.get_model(mode)
            if not session:
                session = self.models.get('general')
            
            # Remove background
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: remove(image_data, session=session)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Background removal failed: {e}")
            raise RuntimeError(f"Background removal failed: {e}")
    
    def remove_background_sync(self, image_data: bytes, mode: str = "general") -> bytes:
        """Remove background using AI models synchronously"""
        if not self.is_available():
            raise RuntimeError("AI models not available")
        
        try:
            from rembg import remove
            
            # Get appropriate model
            session = self.get_model(mode)
            if not session:
                session = self.models.get('general')
            
            # Remove background synchronously
            result = remove(image_data, session=session)
            
            return result
            
        except Exception as e:
            logger.error(f"Background removal failed: {e}")
            raise RuntimeError(f"Background removal failed: {e}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return {
            "available": self.is_available(),
            "rembg_available": self.rembg_available,
            "models_loaded": self.model_loaded,
            "loaded_models": list(self.models.keys()) if self.model_loaded else [],
            "config": {
                "enable_ai_models": settings.enable_ai_models,
                "rembg_model": settings.rembg_model,
                "portrait_model": settings.portrait_model,
                "enable_modnet": settings.enable_modnet,
                "models_path": settings.ai_models_path
            }
        }


# Global AI model manager instance
ai_model_manager = AIModelManager()


async def get_ai_models() -> AIModelManager:
    """Dependency to get AI model manager"""
    return ai_model_manager


def get_ai_model_manager() -> AIModelManager:
    """Get AI model manager instance synchronously"""
    return ai_model_manager


async def initialize_ai_models():
    """Initialize AI models on startup"""
    await ai_model_manager.initialize()


async def shutdown_ai_models():
    """Cleanup AI models on shutdown"""
    # Models don't need explicit cleanup
    pass