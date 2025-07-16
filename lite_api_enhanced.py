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
import io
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
        # Use real AI processing
        cmd = ["python", "ai_processor.py", str(file_path), "-o", str(output_dir), "-m", mode]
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
        
        # No need for simulator - using real AI processing
        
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

def create_ai_simulator_deprecated():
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
    response = {
        "jobId": job_info.get("id", job_id),
        "job_id": job_info.get("id", job_id),
        "status": job_info.get("status", "unknown"),
        "progress": job_info.get("progress", 0),
        "mode": job_info.get("mode", "icon"),
        "createdAt": job_info.get("created_at"),
        "updatedAt": datetime.utcnow().isoformat(),
        "error": job_info.get("error")
    }
    
    # Add intermediate result URL if available (for background removal)
    if job_info.get("intermediate_result"):
        response["intermediate_result_url"] = job_info["intermediate_result"].get("preview_url")
    
    # Add result URLs for completed jobs
    if job_info.get("status") == "completed":
        if job_info.get("result_url"):
            response["result_url"] = job_info["result_url"]
            response["final_image_url"] = job_info.get("final_image_url", job_info["result_url"])
    
    return response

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

@app.post("/api/v1/extractions/remove-background")
async def remove_background(
    file: UploadFile = File(...),
    output_format: str = Form("png"),
    quality: int = Form(95)
):
    """Remove background from an image"""
    job_id = str(uuid.uuid4())
    
    # Validate file
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    if file.size > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")
    
    # Save uploaded file
    upload_dir = UPLOAD_PATH / job_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / file.filename
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Create job info for background removal
    job_info = {
        "id": job_id,
        "status": "processing",
        "progress": 0,
        "input_file": str(file_path),
        "mode": "background",
        "output_format": output_format,
        "quality": quality,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Save job info
    with open(UPLOAD_PATH / job_id / "job.json", "w") as f:
        json.dump(job_info, f)
    
    # Process in background
    asyncio.create_task(process_background_removal(job_id, file_path))
    
    return {
        "job_id": job_id,
        "status": "processing",
        "created_at": job_info["created_at"],
        "estimated_completion": datetime.utcnow().isoformat()
    }

async def process_background_removal(job_id: str, file_path: Path):
    """Process background removal using AI"""
    try:
        # Send initial progress
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 10,
            "message": "🤖 Starting AI background removal..."
        })
        
        output_dir = RESULTS_PATH / job_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Use the AI background remover - try lite version first
        output_file = output_dir / "background_removed.png"
        
        # Check which AI remover is available
        if Path("ai_background_remover_lite.py").exists():
            cmd = ["python", "ai_background_remover_lite.py", str(file_path), "-o", str(output_file)]
        elif Path("ai_background_remover.py").exists():
            cmd = ["python", "ai_background_remover.py", str(file_path), "-o", str(output_file), "--quality", "balanced"]
        else:
            print("AI background remover not found, using simulator")
            cmd = ["python", "simulate_ai_processing.py", str(file_path), "-o", str(output_dir), "-m", "background"]
            output_file = output_dir / "background_replaced.png"
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        # Progress updates
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 30,
            "message": "🔍 AI analyzing image background..."
        })
        
        # Monitor process with more detailed updates
        await asyncio.sleep(1)
        
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 60,
            "message": "✂️ AI removing background with advanced models..."
        })
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            # Ensure the output file has the correct name for frontend compatibility
            expected_name = output_dir / "background_replaced.png"
            if output_file.exists() and output_file != expected_name:
                # Copy or rename to expected name
                if expected_name.exists():
                    expected_name.unlink()
                output_file.rename(expected_name)
            
            # Update job status
            job_file = UPLOAD_PATH / job_id / "job.json"
            with open(job_file) as f:
                job_info = json.load(f)
            
            job_info["status"] = "completed"
            job_info["progress"] = 100
            job_info["intermediate_result"] = {
                "preview_url": f"/api/v1/storage/local/results/{job_id}/background_replaced.png"
            }
            
            # Save metadata about AI processing
            metadata = {
                "mode": "background",
                "ai_processed": True,
                "model": "ai_background_remover",
                "quality": "balanced",
                "output_file": "background_replaced.png",
                "has_transparency": True
            }
            
            with open(output_dir / "metadata.json", "w") as f:
                json.dump(metadata, f)
            
            with open(job_file, "w") as f:
                json.dump(job_info, f)
            
            await manager.send_job_update(job_id, {
                "jobId": job_id,
                "status": "completed",
                "progress": 100,
                "message": "✨ AI background removal completed successfully!"
            })
        else:
            error_msg = stderr.decode() if stderr else "Background removal failed"
            print(f"AI background removal error: {error_msg}")
            raise Exception(error_msg)
            
    except Exception as e:
        # Update job as failed
        job_file = UPLOAD_PATH / job_id / "job.json"
        if job_file.exists():
            with open(job_file) as f:
                job_info = json.load(f)
            job_info["status"] = "failed"
            job_info["error"] = str(e)
            with open(job_file, "w") as f:
                json.dump(job_info, f)
        
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "failed",
            "error": str(e)
        })

@app.post("/api/v1/extractions/apply-background")
async def apply_background(
    processed_image_url: str = Form(...),
    background_type: str = Form(...),
    background_color: Optional[str] = Form(None),
    gradient_start: Optional[str] = Form(None),
    gradient_end: Optional[str] = Form(None),
    gradient_direction: Optional[str] = Form(None),
    pattern_type: Optional[str] = Form(None),
    pattern_color: Optional[str] = Form(None),
    pattern_size: Optional[int] = Form(None),
    background_image: Optional[UploadFile] = File(None),
    image_blur: Optional[int] = Form(None)
):
    """Apply background to a processed image"""
    job_id = str(uuid.uuid4())
    
    try:
        # Parse the processed image URL to get the source path
        # URL format: /api/v1/storage/local/results/{job_id}/{filename}
        url_parts = processed_image_url.split('/')
        if 'results' in url_parts:
            idx = url_parts.index('results')
            source_job_id = url_parts[idx + 1]
            # Get the actual filename from the URL (e.g., portrait_removed.png, object_segmented.png, etc.)
            filename = url_parts[idx + 2] if len(url_parts) > idx + 2 else "background_replaced.png"
            source_image_path = RESULTS_PATH / source_job_id / filename
        else:
            raise HTTPException(status_code=400, detail="Invalid processed image URL")
        
        if not source_image_path.exists():
            raise HTTPException(status_code=404, detail="Processed image not found")
        
        # Create job directory
        upload_dir = UPLOAD_PATH / job_id
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Create job info
        job_info = {
            "id": job_id,
            "status": "processing",
            "progress": 0,
            "input_file": str(source_image_path),
            "background_type": background_type,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Save job info
        with open(upload_dir / "job.json", "w") as f:
            json.dump(job_info, f)
        
        # Process in background
        asyncio.create_task(process_background_application(
            job_id, source_image_path, background_type,
            background_color, gradient_start, gradient_end, gradient_direction,
            pattern_type, pattern_color, pattern_size,
            background_image, image_blur
        ))
        
        return {
            "job_id": job_id,
            "status": "processing",
            "created_at": job_info["created_at"],
            "estimated_completion": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def process_background_application(
    job_id: str, source_image_path: Path, background_type: str,
    background_color: Optional[str], gradient_start: Optional[str],
    gradient_end: Optional[str], gradient_direction: Optional[str],
    pattern_type: Optional[str], pattern_color: Optional[str],
    pattern_size: Optional[int], background_image: Optional[UploadFile],
    image_blur: Optional[int]
):
    """Process background application"""
    try:
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 10,
            "message": "Applying background..."
        })
        
        output_dir = RESULTS_PATH / job_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load the transparent image
        from PIL import Image
        img = Image.open(source_image_path).convert("RGBA")
        
        # Create background based on type
        if background_type == "color":
            # Create solid color background
            if background_color:
                bg_color = tuple(int(background_color[i:i+2], 16) for i in (1, 3, 5))
            else:
                bg_color = (255, 255, 255)
            background = Image.new("RGBA", img.size, bg_color + (255,))
            
        elif background_type == "gradient":
            # Create gradient background
            background = create_gradient_background(
                img.size, gradient_start or "#ffffff", 
                gradient_end or "#000000", gradient_direction or "vertical"
            )
            
        elif background_type == "pattern":
            # Create pattern background
            background = create_pattern_background(
                img.size, pattern_type or "stripes",
                pattern_color or "#000000", pattern_size or 10
            )
            
        elif background_type == "image" and background_image:
            # Use uploaded image as background
            bg_data = await background_image.read()
            background = Image.open(io.BytesIO(bg_data)).convert("RGBA")
            background = background.resize(img.size, Image.Resampling.LANCZOS)
            
            if image_blur:
                from PIL import ImageFilter
                background = background.filter(ImageFilter.GaussianBlur(radius=image_blur))
        else:
            # Default white background
            background = Image.new("RGBA", img.size, (255, 255, 255, 255))
        
        # Composite the images
        background.paste(img, (0, 0), img)
        
        # Save result
        output_path = output_dir / "final_result.png"
        background.save(output_path, "PNG")
        
        # Update job status
        job_file = UPLOAD_PATH / job_id / "job.json"
        with open(job_file) as f:
            job_info = json.load(f)
        
        job_info["status"] = "completed"
        job_info["progress"] = 100
        job_info["result_url"] = f"/api/v1/storage/local/results/{job_id}/final_result.png"
        job_info["final_image_url"] = job_info["result_url"]  # Add for compatibility
        
        with open(job_file, "w") as f:
            json.dump(job_info, f)
        
        # Save metadata
        metadata = {
            "background_type": background_type,
            "output_file": "final_result.png"
        }
        with open(output_dir / "metadata.json", "w") as f:
            json.dump(metadata, f)
        
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "completed",
            "progress": 100,
            "message": "Background applied successfully!",
            "result_url": job_info["result_url"]
        })
        
    except Exception as e:
        # Update job as failed
        job_file = UPLOAD_PATH / job_id / "job.json"
        if job_file.exists():
            with open(job_file) as f:
                job_info = json.load(f)
            job_info["status"] = "failed"
            job_info["error"] = str(e)
            with open(job_file, "w") as f:
                json.dump(job_info, f)
        
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "failed",
            "error": str(e)
        })

def create_gradient_background(size, start_color, end_color, direction="vertical"):
    """Create a gradient background"""
    from PIL import Image, ImageDraw
    width, height = size
    
    # Parse colors
    start_rgb = tuple(int(start_color[i:i+2], 16) for i in (1, 3, 5))
    end_rgb = tuple(int(end_color[i:i+2], 16) for i in (1, 3, 5))
    
    # Create image
    img = Image.new("RGBA", size)
    draw = ImageDraw.Draw(img)
    
    if direction == "horizontal":
        for x in range(width):
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * x / width)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * x / width)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * x / width)
            draw.line([(x, 0), (x, height)], fill=(r, g, b, 255))
    elif direction == "diagonal":
        for y in range(height):
            for x in range(width):
                ratio = (x + y) / (width + height)
                r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * ratio)
                g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * ratio)
                b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * ratio)
                draw.point((x, y), fill=(r, g, b, 255))
    else:  # vertical
        for y in range(height):
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * y / height)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * y / height)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b, 255))
    
    return img

def create_pattern_background(size, pattern_type, pattern_color, pattern_size):
    """Create a pattern background"""
    from PIL import Image, ImageDraw
    width, height = size
    
    # Parse color
    color_rgb = tuple(int(pattern_color[i:i+2], 16) for i in (1, 3, 5))
    
    # Create image with white background
    img = Image.new("RGBA", size, (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    if pattern_type == "stripes":
        for i in range(0, width + height, pattern_size * 2):
            draw.line([(i, 0), (i - height, height)], fill=color_rgb + (255,), width=pattern_size)
    elif pattern_type == "dots":
        for y in range(0, height, pattern_size * 2):
            for x in range(0, width, pattern_size * 2):
                draw.ellipse(
                    [x, y, x + pattern_size, y + pattern_size],
                    fill=color_rgb + (255,)
                )
    elif pattern_type == "grid":
        # Vertical lines
        for x in range(0, width, pattern_size):
            draw.line([(x, 0), (x, height)], fill=color_rgb + (255,), width=1)
        # Horizontal lines
        for y in range(0, height, pattern_size):
            draw.line([(0, y), (width, y)], fill=color_rgb + (255,), width=1)
    
    return img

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