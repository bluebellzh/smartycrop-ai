"""
Simplified FastAPI application for testing optimized extractors
"""
import os
import asyncio
import logging
from typing import Dict, Any, List
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our optimized services
try:
    from app.services.stateless_processing import StatelessProcessingService
    logger.info("✅ Optimized processing service imported successfully")
except ImportError as e:
    logger.error(f"❌ Failed to import optimized service: {e}")
    StatelessProcessingService = None

# Create FastAPI app
app = FastAPI(
    title="Optimized Icon Extractor API",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ExtractionRequest(BaseModel):
    grid_rows: int = 3
    grid_cols: int = 3
    quality: str = "balanced"

class ExtractionResponse(BaseModel):
    job_id: str
    status: str
    icons_count: int
    processing_time: float
    message: str
    files: Dict[str, str] = {}

# Global processing service
processing_service = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global processing_service
    try:
        if StatelessProcessingService:
            processing_service = StatelessProcessingService()
            logger.info("🚀 Optimized StatelessProcessingService initialized")
        else:
            logger.warning("⚠️  Using fallback processing")
    except Exception as e:
        logger.error(f"❌ Failed to initialize processing service: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global processing_service
    if processing_service:
        try:
            await processing_service.__aexit__(None, None, None)
        except:
            pass

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Optimized Icon Extractor API",
        "version": "2.0.0",
        "status": "ready",
        "features": [
            "Real AI Models (RMBG-1.4, U2Net)",
            "Batch Processing", 
            "Intelligent Caching",
            "Memory Management"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        status = "healthy" if processing_service else "degraded"
        return {
            "status": status,
            "timestamp": time.time(),
            "services": {
                "processing": processing_service is not None,
                "ai_models": True,
                "cache": True
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}

@app.post("/api/v1/extractions/", response_model=ExtractionResponse)
async def create_extraction(
    file: UploadFile = File(...),
    grid_rows: int = Form(3),
    grid_cols: int = Form(3),
    quality: str = Form("balanced")
):
    """Extract icons from uploaded image using optimized processing"""
    if not processing_service:
        raise HTTPException(status_code=503, detail="Processing service not available")
    
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Generate job ID
    import uuid
    job_id = str(uuid.uuid4())
    
    try:
        # Read file data
        file_data = await file.read()
        logger.info(f"📁 Processing file: {file.filename} ({len(file_data)} bytes)")
        
        # Progress tracking
        progress_messages = []
        async def progress_callback(progress: int, message: str):
            progress_messages.append(f"{progress}% - {message}")
            logger.info(f"📊 {job_id}: {progress}% - {message}")
        
        # Process using optimized service
        start_time = time.time()
        
        options = {
            "grid_rows": grid_rows,
            "grid_cols": grid_cols,
            "quality": quality,
            "grid_spacing": 2,
            "grid_padding": 5
        }
        
        result = await processing_service.process_image(
            file_data=file_data,
            mode="icon",
            options=options,
            progress_callback=progress_callback
        )
        
        processing_time = time.time() - start_time
        
        # Extract results
        icons_count = len(result.get("icons", []))
        files = result.get("files", {})
        
        # Convert file data to base64 for response (first 3 files only for demo)
        import base64
        response_files = {}
        for i, (filename, file_data) in enumerate(files.items()):
            if i < 3:  # Limit response size
                response_files[filename] = base64.b64encode(file_data).decode('utf-8')
        
        logger.info(f"✅ {job_id}: Completed in {processing_time:.2f}s - {icons_count} icons")
        
        return ExtractionResponse(
            job_id=job_id,
            status="completed",
            icons_count=icons_count,
            processing_time=processing_time,
            message=f"Successfully extracted {icons_count} icons using optimized AI processing",
            files=response_files
        )
        
    except Exception as e:
        logger.error(f"❌ {job_id}: Processing failed: {e}")
        import traceback
        traceback.print_exc()
        
        raise HTTPException(
            status_code=500, 
            detail=f"Processing failed: {str(e)}"
        )

@app.post("/api/v1/extractions/test")
async def test_extraction():
    """Test endpoint using the animal_moods.jpeg file"""
    if not processing_service:
        raise HTTPException(status_code=503, detail="Processing service not available")
    
    from pathlib import Path
    test_image_path = Path("animal_moods.jpeg")
    
    if not test_image_path.exists():
        # Try different locations
        possible_paths = [
            Path("../animal_moods.jpeg"),
            Path("../../animal_moods.jpeg"),
            Path("/Users/haiyanzhang/dev/iconExtractor/animal_moods.jpeg")
        ]
        
        for path in possible_paths:
            if path.exists():
                test_image_path = path
                break
        else:
            raise HTTPException(status_code=404, detail="Test image not found")
    
    try:
        with open(test_image_path, 'rb') as f:
            file_data = f.read()
        
        start_time = time.time()
        result = await processing_service.process_image(
            file_data=file_data,
            mode="icon",
            options={"grid_rows": 3, "grid_cols": 3, "quality": "balanced"}
        )
        processing_time = time.time() - start_time
        
        return {
            "status": "success",
            "processing_time": processing_time,
            "icons_count": len(result.get("icons", [])),
            "message": "Test extraction completed successfully"
        }
        
    except Exception as e:
        logger.error(f"Test extraction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/cache/stats")
async def get_cache_stats():
    """Get cache performance statistics"""
    if not processing_service:
        raise HTTPException(status_code=503, detail="Processing service not available")
    
    try:
        stats = await processing_service.get_cache_stats()
        return stats
    except Exception as e:
        logger.error(f"Failed to get cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)