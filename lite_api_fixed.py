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
from typing import Dict, Set

app = FastAPI(title="Icon Extractor Lite API")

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

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "lite"}

@app.post("/api/v1/extractions/")
async def create_extraction(
    file: UploadFile = File(...), 
    grid_rows: int = Form(None), 
    grid_cols: int = Form(None),
    custom_grid_lines: str = Form(None)
):
    """Create a new icon extraction job"""
    job_id = str(uuid.uuid4())
    
    # Save uploaded file
    upload_dir = UPLOAD_PATH / job_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / file.filename
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Create job info
    job_info = {
        "id": job_id,
        "status": "processing",
        "progress": 0,
        "input_file": str(file_path),
        "grid": {"rows": grid_rows, "cols": grid_cols} if grid_rows and grid_cols else None,
        "custom_grid_lines": json.loads(custom_grid_lines) if custom_grid_lines else None,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Save job info
    with open(UPLOAD_PATH / job_id / "job.json", "w") as f:
        json.dump(job_info, f)
    
    # Run extraction in background (simplified for lite version)
    output_dir = RESULTS_PATH / job_id
    cmd = ["python", "pure_ai_icon_extractor.py", str(file_path), "-o", str(output_dir), "--ai-quality", "ultra"]
    
    # Handle custom grid lines if provided
    if custom_grid_lines:
        cmd.extend(["--custom-grid-lines", custom_grid_lines])
    elif grid_rows and grid_cols:
        cmd.extend(["-g", str(grid_rows), str(grid_cols)])
    
    # Run async in background
    asyncio.create_task(run_extraction(job_id, cmd))
    
    return {"jobId": job_id, "status": "processing"}

async def run_extraction(job_id: str, cmd: list):
    """Run extraction command and update job status with real-time progress"""
    try:
        # Send initial progress update
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "processing",
            "progress": 5,
            "message": "Analyzing image structure..."
        })
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        # Track progress based on time and output
        progress_stages = [
            (10, "Analyzing image structure..."),
            (35, "Detecting grid layout..."),
            (70, "Extracting individual icons..."),
            (90, "Preparing downloads...")
        ]
        
        stage_index = 0
        start_time = asyncio.get_event_loop().time()
        
        # Monitor process in background
        async def monitor_progress():
            nonlocal stage_index
            while process.returncode is None:
                elapsed = asyncio.get_event_loop().time() - start_time
                
                # Progress based on elapsed time (estimate ~10 seconds for processing)
                if stage_index < len(progress_stages):
                    expected_time = 10.0  # seconds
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
                    "message": "Icon extraction completed!"
                })
            else:
                job_info["status"] = "failed"
                job_info["error"] = stderr.decode() if stderr else "Unknown error"
                
                # Send failure update
                await manager.send_job_update(job_id, {
                    "jobId": job_id,
                    "status": "failed",
                    "progress": 0,
                    "message": f"Extraction failed: {job_info['error']}"
                })
            
            with open(job_file, "w") as f:
                json.dump(job_info, f)
    except Exception as e:
        print(f"Error running extraction: {e}")
        await manager.send_job_update(job_id, {
            "jobId": job_id,
            "status": "failed",
            "progress": 0,
            "message": f"Error: {str(e)}"
        })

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
    
    if job_info.get("status") != "completed":
        results_dir = RESULTS_PATH / job_id
        if results_dir.exists() and ((results_dir / "metadata.json").exists() or (results_dir / "ai_extraction_metadata.json").exists()):
            pass  # Results exist, proceed
        else:
            raise HTTPException(status_code=400, detail="Job not completed yet")
    
    results_dir = RESULTS_PATH / job_id
    if not results_dir.exists():
        raise HTTPException(status_code=404, detail="Results not found")
    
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
            "progress": job_info.get("progress", 0)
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
