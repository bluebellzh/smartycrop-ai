from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import os
import json
import uuid
import subprocess
import asyncio
from pathlib import Path
from datetime import datetime
import shutil
from typing import Dict, Set, Optional
from PIL import Image
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Icon Extractor Pro API")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self.job_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, client_id: str = None, job_id: str = None):
        await websocket.accept()
        if job_id:
            if job_id not in self.job_connections:
                self.job_connections[job_id] = set()
            self.job_connections[job_id].add(websocket)
        else:
            if client_id not in self.active_connections:
                self.active_connections[client_id] = set()
            self.active_connections[client_id].add(websocket)

    def disconnect(self, websocket: WebSocket, client_id: str = None, job_id: str = None):
        if job_id and job_id in self.job_connections:
            self.job_connections[job_id].discard(websocket)
            if not self.job_connections[job_id]:
                del self.job_connections[job_id]
        elif client_id and client_id in self.active_connections:
            self.active_connections[client_id].discard(websocket)
            if not self.active_connections[client_id]:
                del self.active_connections[client_id]

    async def send_job_update(self, job_id: str, message: dict):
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

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage paths
STORAGE_PATH = Path("./storage")
UPLOAD_PATH = STORAGE_PATH / "uploads"
RESULTS_PATH = STORAGE_PATH / "results"

# Create directories
UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
RESULTS_PATH.mkdir(parents=True, exist_ok=True)

# Supported processing modes
PROCESSING_MODES = ["icon", "portrait", "object", "background"]

def validate_image_file(file_path: Path) -> bool:
    """Validate if file is a supported image format"""
    try:
        # Check if HEIC support is available
        heic_supported = False
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
            heic_supported = True
            logger.info("HEIC support is available")
        except ImportError:
            logger.warning("HEIC support not available - install pillow-heif for HEIC support")
        
        # Try to open and validate the image
        with Image.open(file_path) as img:
            img.verify()
        return True
    except Exception as e:
        logger.error(f"Image validation failed: {e}")
        return False

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "pro", "features": ["multi-mode", "heic-ready"]}

@app.post("/api/v1/extractions/")
async def create_extraction(
    file: UploadFile = File(...), 
    mode: str = Form("icon"),
    grid_rows: int = Form(None), 
    grid_cols: int = Form(None),
    custom_grid_lines: str = Form(None),
    background_color: str = Form(None)
):
    """Create a new processing job with support for multiple modes"""
    
    # Validate mode
    if mode not in PROCESSING_MODES:
        raise HTTPException(status_code=400, detail=f"Invalid mode. Must be one of: {', '.join(PROCESSING_MODES)}")
    
    job_id = str(uuid.uuid4())
    logger.info(f"Creating job {job_id} with mode: {mode}")
    
    # Save uploaded file
    upload_dir = UPLOAD_PATH / job_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Determine file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext in ['.heic', '.heif']:
        # Convert HEIC to PNG if possible
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
            
            # Save HEIC file temporarily
            heic_path = upload_dir / file.filename
            with open(heic_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Convert to PNG
            png_filename = Path(file.filename).stem + ".png"
            file_path = upload_dir / png_filename
            
            with Image.open(heic_path) as img:
                img.save(file_path, "PNG")
            
            # Remove original HEIC file
            heic_path.unlink()
            logger.info(f"Converted HEIC to PNG: {file_path}")
            
        except ImportError:
            raise HTTPException(
                status_code=400, 
                detail="HEIC files are not supported. Please convert to JPEG/PNG or install pillow-heif."
            )
    else:
        # Save file normally
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
    
    # Validate image
    if not validate_image_file(file_path):
        shutil.rmtree(upload_dir)
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file")
    
    # Create job info
    job_info = {
        "id": job_id,
        "status": "processing",
        "progress": 0,
        "mode": mode,
        "input_file": str(file_path),
        "grid": {"rows": grid_rows, "cols": grid_cols} if grid_rows and grid_cols else None,
        "custom_grid_lines": json.loads(custom_grid_lines) if custom_grid_lines else None,
        "background_color": background_color,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Save job info
    with open(UPLOAD_PATH / job_id / "job.json", "w") as f:
        json.dump(job_info, f)
    
    # Run processing based on mode
    output_dir = RESULTS_PATH / job_id
    
    if mode == "icon":
        # Icon extraction mode
        cmd = ["python", "pure_ai_icon_extractor.py", str(file_path), "-o", str(output_dir), "--ai-quality", "ultra"]
        
        # Handle custom grid lines if provided
        if custom_grid_lines:
            cmd.extend(["--custom-grid-lines", custom_grid_lines])
        elif grid_rows and grid_cols:
            cmd.extend(["-g", str(grid_rows), str(grid_cols)])
    
    elif mode in ["portrait", "object", "background"]:
        # For now, simulate AI processing with a placeholder
        # In production, this would call rembg or similar AI models
        cmd = ["python", "simulate_ai_processing.py", str(file_path), "-o", str(output_dir), "-m", mode]
        if background_color and mode == "background":
            cmd.extend(["-b", background_color])
    
    # Run async in background
    asyncio.create_task(run_processing(job_id, cmd, mode))
    
    return {"jobId": job_id, "status": "processing"}

async def run_processing(job_id: str, cmd: list, mode: str):
    """Run processing command and update job status with real-time progress"""
    try:
        # Send initial progress update
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 5,
            "message": get_initial_message(mode)
        })
        
        # Define progress stages based on mode
        progress_stages = get_progress_stages(mode)
        
        # Check if we need to use the simulator for non-icon modes
        if mode != "icon":
            # Create simulator script if it doesn't exist
            create_ai_simulator()
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stage_index = 0
        start_time = asyncio.get_event_loop().time()
        
        # Monitor process in background
        async def monitor_progress():
            nonlocal stage_index
            while process.returncode is None:
                elapsed = asyncio.get_event_loop().time() - start_time
                
                # Progress based on elapsed time (estimate ~10-15 seconds for processing)
                if stage_index < len(progress_stages):
                    expected_time = 15.0 if mode != "icon" else 10.0
                    time_progress = min(elapsed / expected_time, 0.9) * 100
                    
                    # Check if we should advance to next stage
                    if time_progress >= progress_stages[stage_index][0]:
                        progress, message = progress_stages[stage_index]
                        await manager.send_job_update(job_id, {
                            "jobId": job_id,
                            "status": "processing",
                            "progress": progress,
                            "message": message
                        })
                        stage_index += 1
                
                await asyncio.sleep(0.5)
        
        # Start monitoring
        monitor_task = asyncio.create_task(monitor_progress())
        
        # Wait for process to complete
        stdout, stderr = await process.communicate()
        
        # Cancel monitoring
        monitor_task.cancel()
        try:
            await monitor_task
        except asyncio.CancelledError:
            pass
        
        # Update job status
        job_file = UPLOAD_PATH / job_id / "job.json"
        if job_file.exists():
            with open(job_file) as f:
                job_info = json.load(f)
            
            if process.returncode == 0:
                job_info["status"] = "completed"
                job_info["progress"] = 100
                
                # Send completion update
                await manager.send_job_update(job_id, {
                    "jobId": job_id,
                    "status": "completed",
                    "progress": 100,
                    "message": get_completion_message(mode)
                })
            else:
                job_info["status"] = "failed"
                job_info["error"] = stderr.decode() if stderr else "Unknown error"
                
                # Send failure update
                await manager.send_job_update(job_id, {
                    "jobId": job_id,
                    "status": "failed",
                    "progress": 0,
                    "message": f"Processing failed: {job_info['error']}"
                })
            
            with open(job_file, "w") as f:
                json.dump(job_info, f)
    except Exception as e:
        logger.error(f"Error running processing: {e}")
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "failed",
            "progress": 0,
            "message": f"Error: {str(e)}"
        })

def get_initial_message(mode: str) -> str:
    """Get initial processing message based on mode"""
    messages = {
        "icon": "Analyzing image structure...",
        "portrait": "Detecting portrait boundaries...",
        "object": "Identifying object regions...",
        "background": "Analyzing background areas..."
    }
    return messages.get(mode, "Processing image...")

def get_progress_stages(mode: str) -> list:
    """Get progress stages based on processing mode"""
    if mode == "icon":
        return [
            (10, "Analyzing image structure..."),
            (35, "Detecting grid layout..."),
            (70, "Extracting individual icons..."),
            (90, "Preparing downloads...")
        ]
    elif mode == "portrait":
        return [
            (10, "Detecting portrait boundaries..."),
            (30, "Analyzing facial features..."),
            (60, "Removing background..."),
            (90, "Finalizing portrait extraction...")
        ]
    elif mode == "object":
        return [
            (10, "Identifying object regions..."),
            (35, "Segmenting foreground..."),
            (70, "Refining edges..."),
            (90, "Preparing final image...")
        ]
    elif mode == "background":
        return [
            (10, "Analyzing background areas..."),
            (30, "Separating foreground..."),
            (60, "Applying new background..."),
            (90, "Blending and finalizing...")
        ]
    return [(50, "Processing...")]

def get_completion_message(mode: str) -> str:
    """Get completion message based on mode"""
    messages = {
        "icon": "Icon extraction completed!",
        "portrait": "Portrait extraction completed!",
        "object": "Object segmentation completed!",
        "background": "Background replacement completed!"
    }
    return messages.get(mode, "Processing completed!")

def create_ai_simulator():
    """Create a simulator script for AI processing modes"""
    simulator_path = Path("simulate_ai_processing.py")
    if not simulator_path.exists():
        simulator_code = '''#!/usr/bin/env python3
"""
AI Processing Simulator for Icon Extractor Pro
Simulates portrait removal, object segmentation, and background replacement
"""
import argparse
import json
import shutil
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

def simulate_portrait_removal(input_path, output_path):
    """Simulate portrait background removal"""
    img = Image.open(input_path).convert("RGBA")
    
    # Create a simple mask (center oval for portrait)
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw an oval in the center (simulating portrait detection)
    width, height = img.size
    margin = min(width, height) // 4
    draw.ellipse([margin, margin // 2, width - margin, height - margin // 2], fill=255)
    
    # Apply mask
    img.putalpha(mask)
    
    # Save result
    output_path.mkdir(parents=True, exist_ok=True)
    result_path = output_path / "portrait_removed.png"
    img.save(result_path)
    
    # Create metadata
    metadata = {
        "mode": "portrait",
        "input_size": list(img.size),
        "output_file": str(result_path.name)
    }
    
    with open(output_path / "metadata.json", "w") as f:
        json.dump(metadata, f)
    
    print(f"Portrait removal completed: {result_path}")

def simulate_object_segmentation(input_path, output_path):
    """Simulate object segmentation"""
    img = Image.open(input_path).convert("RGBA")
    
    # Create a simple mask (rectangle in center for object)
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw a rectangle in the center (simulating object detection)
    width, height = img.size
    margin = min(width, height) // 3
    draw.rectangle([margin, margin, width - margin, height - margin], fill=255)
    
    # Apply mask
    img.putalpha(mask)
    
    # Save result
    output_path.mkdir(parents=True, exist_ok=True)
    result_path = output_path / "object_segmented.png"
    img.save(result_path)
    
    # Create metadata
    metadata = {
        "mode": "object",
        "input_size": list(img.size),
        "output_file": str(result_path.name)
    }
    
    with open(output_path / "metadata.json", "w") as f:
        json.dump(metadata, f)
    
    print(f"Object segmentation completed: {result_path}")

def simulate_background_replacement(input_path, output_path, bg_color="#FFFFFF"):
    """Simulate background replacement"""
    img = Image.open(input_path).convert("RGBA")
    
    # Create output with new background
    output_img = Image.new("RGBA", img.size, bg_color)
    
    # Create a simple mask (oval for portrait)
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw an oval in the center
    width, height = img.size
    margin = min(width, height) // 4
    draw.ellipse([margin, margin // 2, width - margin, height - margin // 2], fill=255)
    
    # Composite the original image over the new background using the mask
    output_img.paste(img, (0, 0), mask)
    
    # Save result
    output_path.mkdir(parents=True, exist_ok=True)
    result_path = output_path / "background_replaced.png"
    output_img.save(result_path)
    
    # Create metadata
    metadata = {
        "mode": "background",
        "input_size": list(img.size),
        "background_color": bg_color,
        "output_file": str(result_path.name)
    }
    
    with open(output_path / "metadata.json", "w") as f:
        json.dump(metadata, f)
    
    print(f"Background replacement completed: {result_path}")

def main():
    parser = argparse.ArgumentParser(description="Simulate AI processing")
    parser.add_argument("input", help="Input image path")
    parser.add_argument("-o", "--output", required=True, help="Output directory")
    parser.add_argument("-m", "--mode", required=True, choices=["portrait", "object", "background"])
    parser.add_argument("-b", "--background", default="#FFFFFF", help="Background color for replacement mode")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if args.mode == "portrait":
        simulate_portrait_removal(input_path, output_path)
    elif args.mode == "object":
        simulate_object_segmentation(input_path, output_path)
    elif args.mode == "background":
        simulate_background_replacement(input_path, output_path, args.background)

if __name__ == "__main__":
    main()
'''
        with open(simulator_path, "w") as f:
            f.write(simulator_code)
        simulator_path.chmod(0o755)
        logger.info("Created AI processing simulator")

@app.get("/api/v1/extractions/{job_id}")
async def get_job_status(job_id: str):
    """Get job status"""
    job_file = UPLOAD_PATH / job_id / "job.json"
    if not job_file.exists():
        raise HTTPException(status_code=404, detail="Job not found")
    
    with open(job_file) as f:
        job_info = json.load(f)
    
    # Check if results exist
    results_dir = RESULTS_PATH / job_id
    if results_dir.exists() and (results_dir / "metadata.json").exists():
        job_info["status"] = "completed"
        job_info["progress"] = 100
        
        # Load results metadata
        with open(results_dir / "metadata.json") as f:
            job_info["results"] = json.load(f)
    
    # Return in the format expected by frontend
    return {
        "jobId": job_info.get("id", job_id),
        "status": job_info.get("status", "unknown"),
        "progress": job_info.get("progress", 0),
        "mode": job_info.get("mode", "icon"),
        "createdAt": job_info.get("created_at"),
        "updatedAt": datetime.utcnow().isoformat(),
        "error": job_info.get("error")
    }

@app.get("/api/v1/extractions/{job_id}/download")
async def download_results(job_id: str):
    """Download extraction results"""
    results_dir = RESULTS_PATH / job_id
    if not results_dir.exists():
        raise HTTPException(status_code=404, detail="Results not found")
    
    # Get job info to determine mode
    job_file = UPLOAD_PATH / job_id / "job.json"
    mode = "icon"
    if job_file.exists():
        with open(job_file) as f:
            job_info = json.load(f)
            mode = job_info.get("mode", "icon")
    
    if mode == "icon":
        # Create a zip file of all icons
        zip_path = RESULTS_PATH / f"{job_id}_icons.zip"
        if not zip_path.exists():
            import zipfile
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                icons_dir = results_dir / "icons"
                if icons_dir.exists():
                    for icon_file in icons_dir.glob("*.png"):
                        zipf.write(icon_file, icon_file.name)
        
        if zip_path.exists():
            return FileResponse(zip_path, media_type="application/zip", filename=f"{job_id}_icons.zip")
    else:
        # For other modes, return the processed image
        processed_files = {
            "portrait": "portrait_removed.png",
            "object": "object_segmented.png",
            "background": "background_replaced.png"
        }
        
        filename = processed_files.get(mode, "processed.png")
        processed_path = results_dir / filename
        
        if processed_path.exists():
            return FileResponse(processed_path, media_type="image/png", filename=filename)
    
    # Fallback to showcase image
    showcase_path = results_dir / "showcase.png"
    if showcase_path.exists():
        return FileResponse(showcase_path, media_type="image/png", filename=f"{job_id}_showcase.png")
    
    raise HTTPException(status_code=404, detail="No results available")

@app.get("/api/v1/extractions/{job_id}/results")
async def get_job_results(job_id: str):
    """Get extraction results in the format expected by frontend"""
    job_file = UPLOAD_PATH / job_id / "job.json"
    if not job_file.exists():
        raise HTTPException(status_code=404, detail="Job not found")
    
    with open(job_file) as f:
        job_info = json.load(f)
    
    mode = job_info.get("mode", "icon")
    
    if job_info.get("status") != "completed":
        results_dir = RESULTS_PATH / job_id
        if results_dir.exists() and ((results_dir / "metadata.json").exists() or (results_dir / "ai_extraction_metadata.json").exists()):
            pass  # Results exist, proceed
        else:
            raise HTTPException(status_code=400, detail="Job not completed yet")
    
    results_dir = RESULTS_PATH / job_id
    if not results_dir.exists():
        raise HTTPException(status_code=404, detail="Results not found")
    
    if mode == "icon":
        # Icon extraction results (existing logic)
        # Load metadata - try both naming patterns
        ai_metadata_path = results_dir / "ai_extraction_metadata.json"
        metadata_path = results_dir / "metadata.json"
        
        if ai_metadata_path.exists():
            with open(ai_metadata_path) as f:
                metadata = json.load(f)
            if "extraction_info" in metadata:
                metadata["grid"] = metadata["extraction_info"].get("grid", {})
        elif metadata_path.exists():
            with open(metadata_path) as f:
                metadata = json.load(f)
        else:
            raise HTTPException(status_code=404, detail="Metadata not found")
        
        # Format icons for frontend
        icons = []
        grid_rows = metadata.get("grid", {}).get("rows", 2)
        grid_cols = metadata.get("grid", {}).get("cols", 2)
        
        icons_dir = results_dir / "icons"
        if icons_dir.exists():
            for r in range(grid_rows):
                for c in range(grid_cols):
                    icon_name = f"icon_r{r+1:02d}_c{c+1:02d}"
                    ai_icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}"
                    
                    icon_path = icons_dir / f"{icon_name}.png"
                    ai_icon_path = icons_dir / f"{ai_icon_name}.png"
                    
                    if ai_icon_path.exists():
                        actual_icon_name = ai_icon_name
                    elif icon_path.exists():
                        actual_icon_name = icon_name
                    else:
                        continue
                    
                    icons.append({
                        "name": icon_name,
                        "position": {"row": r, "col": c},
                        "downloadUrls": {
                            "png": f"http://localhost:8000/api/v1/storage/local/results/{job_id}/icons/{actual_icon_name}.png"
                        }
                    })
        
        return {
            "jobId": job_id,
            "status": "completed",
            "mode": mode,
            "gridInfo": {
                "rows": grid_rows,
                "cols": grid_cols,
                "detectedBackground": {
                    "color": "rgb(255, 255, 255)",
                    "type": "unknown"
                }
            },
            "icons": icons,
            "downloadUrls": {
                "zipAll": f"/api/v1/extractions/{job_id}/download"
            }
        }
    else:
        # Other processing modes
        metadata_path = results_dir / "metadata.json"
        if not metadata_path.exists():
            raise HTTPException(status_code=404, detail="Metadata not found")
        
        with open(metadata_path) as f:
            metadata = json.load(f)
        
        # Determine the output file
        output_files = {
            "portrait": "portrait_removed.png",
            "object": "object_segmented.png",
            "background": "background_replaced.png"
        }
        
        output_file = output_files.get(mode, "processed.png")
        
        return {
            "jobId": job_id,
            "status": "completed",
            "mode": mode,
            "processedImage": {
                "url": f"http://localhost:8000/api/v1/storage/local/results/{job_id}/{output_file}",
                "metadata": metadata
            },
            "downloadUrls": {
                "processed": f"/api/v1/extractions/{job_id}/download"
            }
        }

@app.get("/api/v1/storage/local/{file_path:path}")
async def serve_local_file(file_path: str):
    """Serve files from local storage"""
    full_path = STORAGE_PATH / file_path
    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Determine content type
    content_type = "application/octet-stream"
    if file_path.endswith('.png'):
        content_type = "image/png"
    elif file_path.endswith('.jpg') or file_path.endswith('.jpeg'):
        content_type = "image/jpeg"
    elif file_path.endswith('.json'):
        content_type = "application/json"
    
    return FileResponse(full_path, media_type=content_type)

# Mount storage directory for static file serving
app.mount("/storage", StaticFiles(directory="storage"), name="storage")

# WebSocket endpoints
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """General WebSocket endpoint for real-time updates"""
    client_id = str(uuid.uuid4())
    await manager.connect(websocket, client_id=client_id)
    try:
        while True:
            # Keep connection alive and wait for messages
            data = await websocket.receive_text()
            # Echo back or handle commands
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id=client_id)

@app.websocket("/api/v1/ws/extractions/{job_id}")
async def websocket_job_endpoint(websocket: WebSocket, job_id: str):
    """WebSocket endpoint for job-specific updates"""
    await manager.connect(websocket, job_id=job_id)
    
    # Send initial job status
    job_file = UPLOAD_PATH / job_id / "job.json"
    if job_file.exists():
        with open(job_file) as f:
            job_info = json.load(f)
        await websocket.send_json({
            "jobId": job_id,
            "status": job_info.get("status", "unknown"),
            "progress": job_info.get("progress", 0),
            "mode": job_info.get("mode", "icon")
        })
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, job_id=job_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)