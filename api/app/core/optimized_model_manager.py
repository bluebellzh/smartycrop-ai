"""
Optimized AI Model Manager with Memory-Conscious Loading
========================================================
Ensures AI models are always available while managing memory efficiently.
"""
import asyncio
import time
import logging
import psutil
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    TORCH_AVAILABLE = False
import numpy as np
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

# AI models are ALWAYS available - no fallbacks to non-AI methods
# Real AI models configuration using available ONNX models
MODEL_CONFIGS = {
    "fast": {
        "name": "rmbg_1_4",
        "memory": 40,  # 40MB for RMBG model
        "speed": "fastest",
        "quality": "good",
        "model_path": "models/rmbg-1.4.onnx",
        "required": True  # Always keep this model loaded
    },
    "balanced": {
        "name": "u2net",
        "memory": 170,  # 170MB for U2Net model
        "speed": "fast", 
        "quality": "very_good",
        "model_path": "models/u2net.onnx",
        "required": False
    },
    "high_quality": {
        "name": "u2net_enhanced",
        "memory": 170,  # Same U2Net but with enhanced preprocessing
        "speed": "medium",
        "quality": "excellent",
        "model_path": "models/u2net.onnx",
        "required": False
    },
    "ultra": {
        "name": "sam_mobile",
        "memory": 80,  # 80MB for SAM mobile
        "speed": "slow",
        "quality": "perfect",
        "model_path": "models/sam-mobile.onnx",
        "required": False
    }
}

@dataclass
class ModelInfo:
    model: Any
    last_used: float
    memory_size: int
    quality_level: str
    is_required: bool

class ModelQuality(Enum):
    FAST = "fast"
    BALANCED = "balanced"
    HIGH_QUALITY = "high_quality"
    ULTRA = "ultra"

class OptimizedModelManager:
    """
    Memory-conscious AI model manager that ensures AI models are always available
    while managing memory usage efficiently through LRU eviction.
    """
    
    def __init__(self, max_memory_mb: int = 500):
        """
        Initialize with memory limit and ensure minimum AI model is loaded
        
        Args:
            max_memory_mb: Maximum memory to use for models (default: 500MB, increased from 300MB)
        """
        self.max_memory = max_memory_mb * 1024 * 1024  # Convert to bytes
        self.models: Dict[str, ModelInfo] = {}
        self.current_memory = 0
        self.lock = asyncio.Lock()
        
        # Always ensure minimum AI model is available
        self.minimum_model_quality = ModelQuality.FAST
        self._startup_complete = False
        
        logger.info(f"🤖 OptimizedModelManager initialized with {max_memory_mb}MB limit")
        logger.info("✅ AI models will ALWAYS be available - no non-AI fallbacks")
    
    async def initialize(self):
        """Initialize the model manager and load the minimum required model"""
        async with self.lock:
            if self._startup_complete:
                return
            
            # Always load the minimum model first
            await self._load_required_models()
            self._startup_complete = True
            
            logger.info("🚀 AI Model Manager startup complete")
            logger.info(f"📊 Memory usage: {self.current_memory / 1024 / 1024:.1f}MB / {self.max_memory / 1024 / 1024:.1f}MB")
    
    async def _load_required_models(self):
        """Load all required models that must always be available"""
        for quality, config in MODEL_CONFIGS.items():
            if config.get("required", False):
                logger.info(f"Loading required model: {quality} ({config['name']})")
                await self._load_model_internal(quality, config)
    
    async def get_model(self, quality: str = "balanced") -> Any:
        """
        Get AI model for the specified quality level.
        Guarantees that an AI model is ALWAYS returned.
        
        Args:
            quality: Model quality level (fast/balanced/high_quality/ultra)
            
        Returns:
            AI model instance (never None)
        """
        if not self._startup_complete:
            await self.initialize()
        
        async with self.lock:
            # Try to get the requested model
            if quality in self.models:
                model_info = self.models[quality]
                model_info.last_used = time.time()
                logger.debug(f"✅ Retrieved cached model: {quality}")
                return model_info.model
            
            # Load the requested model if not cached
            if quality in MODEL_CONFIGS:
                config = MODEL_CONFIGS[quality]
                model_size = config["memory"] * 1024 * 1024
                
                # Ensure memory is available
                await self._ensure_memory_available(model_size)
                
                # Load the model
                model = await self._load_model_internal(quality, config)
                logger.info(f"🔄 Loaded new model: {quality}")
                return model
            
            # Fallback to minimum model if requested quality doesn't exist
            logger.warning(f"⚠️  Unknown quality '{quality}', using minimum AI model")
            return await self._get_minimum_model()
    
    async def _get_minimum_model(self) -> Any:
        """Get the minimum required AI model (guaranteed to exist)"""
        min_quality = self.minimum_model_quality.value
        if min_quality in self.models:
            model_info = self.models[min_quality]
            model_info.last_used = time.time()
            return model_info.model
        
        # This should never happen, but if it does, reload the minimum model
        logger.error("🚨 CRITICAL: Minimum AI model not found, reloading...")
        config = MODEL_CONFIGS[min_quality]
        return await self._load_model_internal(min_quality, config)
    
    async def _load_model_internal(self, quality: str, config: Dict) -> Any:
        """Load a specific model and add it to cache"""
        try:
            # Import here to avoid startup delays
            import onnxruntime as ort
            
            # Use absolute path from project root
            model_path = Path(__file__).parent.parent.parent.parent / config["model_path"]
            
            if not model_path.exists():
                logger.error(f"❌ Model file not found: {model_path}")
                raise FileNotFoundError(f"Model file not found: {model_path}")
            
            # Load actual ONNX model
            providers = ['CPUExecutionProvider']
            if TORCH_AVAILABLE and torch.cuda.is_available():
                providers.insert(0, 'CUDAExecutionProvider')
            
            logger.info(f"🔄 Loading real AI model: {model_path}")
            model = ort.InferenceSession(str(model_path), providers=providers)
            
            # Calculate actual memory usage
            memory_size = config["memory"] * 1024 * 1024
            
            # Add to cache
            model_info = ModelInfo(
                model=model,
                last_used=time.time(),
                memory_size=memory_size,
                quality_level=quality,
                is_required=config.get("required", False)
            )
            
            self.models[quality] = model_info
            self.current_memory += memory_size
            
            logger.info(f"✅ Loaded REAL AI model: {quality} ({config['name']}) - {config['memory']}MB")
            logger.info(f"📍 Model path: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"❌ Failed to load REAL model {quality}: {e}")
            
            # For required models, this is critical
            if config.get("required", False):
                logger.error("🚨 CRITICAL: Required model failed to load - this breaks AI-only mode!")
                raise RuntimeError(f"Required AI model failed to load: {e}")
            
            # For optional models, try to get minimum model
            return await self._get_minimum_model()
    
    def _create_mock_model(self, config: Dict) -> Any:
        """Create a mock model for development/testing"""
        logger.info(f"🔧 Creating mock model for {config['name']}")
        
        class MockModel:
            def __init__(self, config):
                self.config = config
                self.name = config["name"]
            
            def run(self, outputs, inputs):
                # Return a simple mask for testing
                input_shape = inputs['input'][0].shape
                mask = np.ones((input_shape[0], 1, input_shape[2], input_shape[3]), dtype=np.float32)
                return [mask]
            
            def predict(self, image):
                # Simple edge-based mask for testing
                h, w = image.shape[:2]
                mask = np.ones((h, w), dtype=np.uint8) * 255
                return mask
        
        return MockModel(config)
    
    async def _ensure_memory_available(self, needed_size: int):
        """Ensure sufficient memory is available by evicting LRU models"""
        while self.current_memory + needed_size > self.max_memory:
            # Find least recently used non-required model
            evict_candidate = None
            oldest_time = float('inf')
            
            for quality, model_info in self.models.items():
                if not model_info.is_required and model_info.last_used < oldest_time:
                    oldest_time = model_info.last_used
                    evict_candidate = quality
            
            if evict_candidate is None:
                # No non-required models to evict
                logger.warning("⚠️  Cannot evict any models - all are required or would exceed memory limit")
                break
            
            # Evict the model
            model_info = self.models.pop(evict_candidate)
            self.current_memory -= model_info.memory_size
            logger.info(f"🗑️  Evicted model: {evict_candidate} (freed {model_info.memory_size / 1024 / 1024:.1f}MB)")
    
    async def get_memory_usage(self) -> Dict[str, float]:
        """Get current memory usage statistics"""
        return {
            "used_mb": self.current_memory / 1024 / 1024,
            "max_mb": self.max_memory / 1024 / 1024,
            "usage_percent": (self.current_memory / self.max_memory) * 100,
            "loaded_models": len(self.models),
            "system_memory_percent": psutil.virtual_memory().percent
        }
    
    async def preload_models(self, qualities: list):
        """Preload specific models for better performance"""
        async with self.lock:
            for quality in qualities:
                if quality not in self.models and quality in MODEL_CONFIGS:
                    await self.get_model(quality)
    
    @asynccontextmanager
    async def get_model_context(self, quality: str = "balanced"):
        """Context manager for getting models with automatic cleanup"""
        model = await self.get_model(quality)
        try:
            yield model
        finally:
            # Model stays in cache for reuse
            pass
    
    async def cleanup(self):
        """Clean up all models"""
        async with self.lock:
            self.models.clear()
            self.current_memory = 0
            logger.info("🧹 All models cleaned up")

# Global model manager instance
model_manager: Optional[OptimizedModelManager] = None

async def get_model_manager() -> OptimizedModelManager:
    """Get the global model manager instance"""
    global model_manager
    if model_manager is None:
        model_manager = OptimizedModelManager()
        await model_manager.initialize()
    return model_manager

async def get_ai_model(quality: str = "balanced") -> Any:
    """Convenience function to get an AI model"""
    manager = await get_model_manager()
    return await manager.get_model(quality)