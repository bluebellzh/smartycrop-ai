"""
Stateless extraction endpoints that maintain compatibility with lite API
"""
import json
import uuid
from typing import Dict, Optional, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.core.config import get_settings
import structlog
from app.services.stateless_processing import StatelessProcessingService

settings = get_settings()
logger = structlog.get_logger(__name__)

router = APIRouter()


class JobCreatedResponse(BaseModel):
    jobId: str
    status: str


class JobStatusResponse(BaseModel):
    jobId: str
    status: str
    progress: int
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    error: Optional[str] = None


class JobResultsResponse(BaseModel):
    jobId: str
    status: str
    gridInfo: Optional[Dict[str, Any]] = None
    icons: Optional[list] = None
    downloadUrls: Optional[Dict[str, str]] = None


class ConnectionManager:
    """WebSocket connection manager for real-time updates"""
    
    def __init__(self):
        self.job_connections: Dict[str, set] = {}
        self.general_connections: set = set()
    
    async def connect(self, websocket: WebSocket, job_id: str = None):
        await websocket.accept()
        if job_id:
            if job_id not in self.job_connections:
                self.job_connections[job_id] = set()
            self.job_connections[job_id].add(websocket)
        else:
            self.general_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket, job_id: str = None):
        if job_id and job_id in self.job_connections:
            self.job_connections[job_id].discard(websocket)
            if not self.job_connections[job_id]:
                del self.job_connections[job_id]
        else:
            self.general_connections.discard(websocket)
    
    async def send_job_update(self, job_id: str, message: Dict[str, Any]):
        """Send update to all connections for a specific job"""
        if job_id in self.job_connections:
            disconnected = []
            for websocket in self.job_connections[job_id]:
                try:
                    await websocket.send_json(message)
                except:
                    disconnected.append(websocket)
            
            # Clean up disconnected websockets
            for ws in disconnected:
                self.job_connections[job_id].discard(ws)


manager = ConnectionManager()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "production"}


@router.post("/api/v1/extractions/", response_model=JobCreatedResponse)
async def create_extraction(
    file: UploadFile = File(...),
    mode: str = Form("icon"),
    grid_rows: Optional[int] = Form(None),
    grid_cols: Optional[int] = Form(None),
    custom_grid_lines: Optional[str] = Form(None),
):
    """
    Create a new extraction job (stateless)
    
    Maintains exact compatibility with lite API
    """
    job_id = str(uuid.uuid4())
    
    try:
        # Read file data
        file_data = await file.read()
        
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail="File must be an image"
            )
        
        if len(file_data) > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 50MB limit"
            )
        
        # Prepare processing options
        options = {
            "quality": "balanced",
            "grid_rows": grid_rows,
            "grid_cols": grid_cols,
        }
        
        # Parse custom grid lines if provided
        if custom_grid_lines:
            try:
                options["custom_grid_lines"] = json.loads(custom_grid_lines)
            except json.JSONDecodeError:
                logger.warning(f"Invalid custom_grid_lines format: {custom_grid_lines}")
        
        # Create progress callback
        async def progress_callback(progress: int, message: str):
            await manager.send_job_update(job_id, {
                "job_id": job_id,  # Note: underscore format for WebSocket
                "status": "processing",
                "progress": progress,
                "stage": message
            })
        
        # Process in background
        import asyncio
        asyncio.create_task(
            process_extraction_job(job_id, file_data, mode, options, progress_callback)
        )
        
        logger.info(f"Created extraction job {job_id} with mode {mode}")
        
        return JobCreatedResponse(
            jobId=job_id,
            status="processing"
        )
        
    except Exception as e:
        logger.error(f"Failed to create extraction job: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create extraction job: {str(e)}"
        )


@router.get("/api/v1/extractions/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """Get job status"""
    # For stateless mode, we'll use Redis to store temporary job status
    # or return a simple response since jobs are processed immediately
    
    # In a real implementation, you'd check Redis for job status
    # For now, we'll return a simple response
    return JobStatusResponse(
        jobId=job_id,
        status="completed",  # Stateless jobs complete immediately
        progress=100,
        createdAt=datetime.utcnow().isoformat(),
        updatedAt=datetime.utcnow().isoformat()
    )


@router.get("/api/v1/extractions/{job_id}/results")
async def get_job_results(job_id: str):
    """Get job results"""
    # For stateless mode, results are cached in Redis
    # This is a placeholder - in production you'd fetch from cache
    
    # Try to get results from Redis cache
    try:
        import redis.asyncio as redis
        redis_client = redis.from_url(settings.redis_url)
        cached_result = await redis_client.get(f"results:{job_id}")
        
        if cached_result:
            import pickle
            results = pickle.loads(cached_result)
            
            # Format results for frontend compatibility
            if results.get("mode") == "icon":
                return format_icon_results(job_id, results)
            else:
                return format_portrait_object_results(job_id, results)
        else:
            raise HTTPException(
                status_code=404,
                detail="Results not found or expired"
            )
            
    except Exception as e:
        logger.error(f"Failed to get results for job {job_id}: {e}")
        raise HTTPException(
            status_code=404,
            detail="Results not found"
        )


@router.get("/api/v1/extractions/{job_id}/download")
async def download_results(job_id: str):
    """Download results as ZIP file"""
    try:
        import redis.asyncio as redis
        redis_client = redis.from_url(settings.redis_url)
        cached_result = await redis_client.get(f"results:{job_id}")
        
        if cached_result:
            import pickle
            results = pickle.loads(cached_result)
            
            # Create ZIP file
            async with StatelessProcessingService() as service:
                zip_data = await service.create_zip_response(results)
            
            return Response(
                content=zip_data,
                media_type="application/zip",
                headers={
                    "Content-Disposition": f"attachment; filename={job_id}_results.zip"
                }
            )
        else:
            raise HTTPException(
                status_code=404,
                detail="Results not found or expired"
            )
            
    except Exception as e:
        logger.error(f"Failed to download results for job {job_id}: {e}")
        raise HTTPException(
            status_code=404,
            detail="Results not found"
        )


@router.post("/api/v1/extractions/apply-background")
async def apply_background(
    job_id: str = Form(...),
    background_type: str = Form(...),
    background_value: Optional[str] = Form(None),
    gradient_start: Optional[str] = Form(None),
    gradient_end: Optional[str] = Form(None),
    gradient_direction: Optional[str] = Form(None),
    pattern_type: Optional[str] = Form(None),
    image_url: Optional[str] = Form(None),
    image_blur: Optional[int] = Form(None)
):
    """Apply background to processed image"""
    new_job_id = str(uuid.uuid4())
    
    try:
        # Get original results
        import redis.asyncio as redis
        redis_client = redis.from_url(settings.redis_url)
        cached_result = await redis_client.get(f"results:{job_id}")
        
        if not cached_result:
            raise HTTPException(
                status_code=404,
                detail="Original job results not found"
            )
        
        import pickle
        results = pickle.loads(cached_result)
        
        # Prepare background configuration
        background_config = {"type": background_type}
        
        if background_type == "color":
            background_config["value"] = background_value or "#FFFFFF"
        elif background_type == "gradient":
            background_config["start"] = gradient_start or "#FFFFFF"
            background_config["end"] = gradient_end or "#000000"
            background_config["direction"] = gradient_direction or "vertical"
        elif background_type == "pattern":
            background_config["pattern"] = pattern_type or "dots"
        elif background_type == "image":
            background_config["image_url"] = image_url
            background_config["blur"] = image_blur or 0
        
        # Apply background to all processed images
        async with StatelessProcessingService() as service:
            new_results = {"mode": results["mode"], "files": {}, "metadata": results.get("metadata", {})}
            
            for filename, file_data in results.get("files", {}).items():
                if filename.endswith(".png"):
                    processed_data = await service._apply_background(file_data, background_config)
                    new_results["files"][filename] = processed_data
            
            # Cache new results
            await redis_client.setex(
                f"results:{new_job_id}",
                settings.cache_ttl,
                pickle.dumps(new_results)
            )
        
        logger.info(f"Applied background to job {job_id}, created new job {new_job_id}")
        
        return JobCreatedResponse(
            jobId=new_job_id,
            status="completed"
        )
        
    except Exception as e:
        logger.error(f"Failed to apply background: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to apply background: {str(e)}"
        )


@router.get("/api/v1/storage/local/{file_path:path}")
async def serve_local_file(file_path: str):
    """Serve files from local storage"""
    try:
        from app.services.storage import get_storage_service
        from fastapi.responses import FileResponse
        import os
        
        storage_service = get_storage_service()
        
        # Check if file exists
        if not await storage_service.file_exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Get the full path
        full_path = storage_service.storage_path / file_path
        
        if not full_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=str(full_path),
            filename=os.path.basename(file_path)
        )
        
    except Exception as e:
        logger.error(f"Failed to serve local file {file_path}: {e}")
        raise HTTPException(status_code=404, detail="File not found")


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """General WebSocket endpoint"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@router.websocket("/api/v1/ws/extractions/{job_id}")
async def websocket_job_endpoint(websocket: WebSocket, job_id: str):
    """Job-specific WebSocket endpoint"""
    await manager.connect(websocket, job_id=job_id)
    
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, job_id=job_id)


async def process_extraction_job(
    job_id: str,
    file_data: bytes,
    mode: str,
    options: Dict[str, Any],
    progress_callback: callable
):
    """Process extraction job in background"""
    try:
        async with StatelessProcessingService() as service:
            # Process the image
            results = await service.process_image(
                file_data=file_data,
                mode=mode,
                options=options,
                progress_callback=progress_callback
            )
            
            # Store results in Redis cache
            import redis.asyncio as redis
            import pickle
            
            redis_client = redis.from_url(settings.redis_url)
            await redis_client.setex(
                f"results:{job_id}",
                settings.cache_ttl,
                pickle.dumps(results)
            )
            
            # Send completion notification
            await manager.send_job_update(job_id, {
                "job_id": job_id,
                "status": "completed",
                "progress": 100,
                "stage": "Processing complete!"
            })
            
            logger.info(f"Completed processing job {job_id}")
            
    except Exception as e:
        logger.error(f"Failed to process job {job_id}: {e}")
        
        # Send failure notification
        await manager.send_job_update(job_id, {
            "job_id": job_id,
            "status": "failed",
            "progress": 0,
            "stage": f"Processing failed: {str(e)}"
        })


def format_icon_results(job_id: str, results: Dict[str, Any]) -> Dict[str, Any]:
    """Format icon extraction results for frontend compatibility"""
    grid_info = results.get("metadata", {}).get("grid", {})
    
    # Format icons list
    icons = []
    for icon_data in results.get("icons", []):
        icons.append({
            "name": icon_data["name"],
            "position": icon_data["position"],
            "downloadUrls": {
                "png": f"/api/v1/storage/local/results/{job_id}/icons/{icon_data['filename']}"
            }
        })
    
    return {
        "jobId": job_id,
        "status": "completed",
        "gridInfo": {
            "rows": grid_info.get("rows", 2),
            "cols": grid_info.get("cols", 2),
            "totalIcons": len(icons),
            "detectedBackground": {
                "color": "rgb(255, 255, 255)",
                "type": "unknown"
            }
        },
        "icons": icons,
        "downloadUrls": {
            "zipAll": f"/api/v1/extractions/{job_id}/download",
            "showcase": f"/api/v1/storage/local/results/{job_id}/showcase.png"
        }
    }


def format_portrait_object_results(job_id: str, results: Dict[str, Any]) -> Dict[str, Any]:
    """Format portrait/object processing results for frontend compatibility"""
    mode = results.get("mode", "portrait")
    
    # Get the main result file
    main_file = None
    for filename in results.get("files", {}):
        if filename.endswith("_processed.png") or filename.endswith("_removed.png") or filename.endswith("_segmented.png"):
            main_file = filename
            break
    
    return {
        "jobId": job_id,
        "status": "completed",
        "mode": mode,
        "result": {
            "filename": main_file,
            "downloadUrl": f"/api/v1/storage/local/results/{job_id}/{main_file}"
        },
        "downloadUrls": {
            "zipAll": f"/api/v1/extractions/{job_id}/download"
        },
        "metadata": results.get("metadata", {})
    }