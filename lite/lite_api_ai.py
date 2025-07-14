from fastapi import FastAPI, UploadFile, File, Form, HTTPException, WebSocket, WebSocketDisconnect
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
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Icon Extractor AI API")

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
    return {"status": "healthy", "version": "ai-enhanced"}

@app.post("/api/v1/extractions/")
async def create_extraction(
    file: UploadFile = File(...), 
    grid_rows: int = Form(None), 
    grid_cols: int = Form(None),
    custom_grid_lines: str = Form(None)
):
    """Create a new icon extraction job using AI-enhanced extraction"""
    job_id = str(uuid.uuid4())
    
    # Save uploaded file
    upload_dir = UPLOAD_PATH / job_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / file.filename
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Parse custom grid lines if provided
    parsed_grid_lines = None
    if custom_grid_lines:
        try:
            parsed_grid_lines = json.loads(custom_grid_lines)
        except json.JSONDecodeError:
            logger.warning(f"Invalid custom_grid_lines format: {custom_grid_lines}")
    
    # Create job info
    job_info = {
        "id": job_id,
        "status": "processing",
        "progress": 0,
        "input_file": str(file_path),
        "grid": {"rows": grid_rows, "cols": grid_cols} if grid_rows and grid_cols else None,
        "custom_grid_lines": parsed_grid_lines,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Save job info
    with open(UPLOAD_PATH / job_id / "job.json", "w") as f:
        json.dump(job_info, f)
    
    # Run extraction in background
    output_dir = RESULTS_PATH / job_id
    
    # Always use the fixed pure AI icon extractor
    extractor_path = Path(__file__).parent.parent / "pure_ai_icon_extractor.py"
    cmd = ["python", str(extractor_path), str(file_path), "-o", str(output_dir), "--ai-quality", "ultra"]
    
    if grid_rows and grid_cols:
        cmd.extend(["-g", str(grid_rows), str(grid_cols)])
    
    if parsed_grid_lines:
        # Add custom grid lines as JSON string
        cmd.extend(["--custom-grid-lines", json.dumps(parsed_grid_lines)])
    
    # Run async in background
    asyncio.create_task(run_extraction(job_id, cmd))
    
    return {"jobId": job_id, "status": "processing"}

async def run_extraction(job_id: str, cmd: list):
    """Run extraction process asynchronously"""
    try:
        logger.info(f"Running extraction for job {job_id}: {' '.join(cmd)}")
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            logger.info(f"Extraction completed for job {job_id}")
            # Update job status
            job_file = UPLOAD_PATH / job_id / "job.json"
            with open(job_file) as f:
                job_info = json.load(f)
            job_info["status"] = "completed"
            job_info["progress"] = 100
            with open(job_file, "w") as f:
                json.dump(job_info, f)
        else:
            logger.error(f"Extraction failed for job {job_id}: {stderr.decode()}")
            # Update job status with error
            job_file = UPLOAD_PATH / job_id / "job.json"
            with open(job_file) as f:
                job_info = json.load(f)
            job_info["status"] = "failed"
            job_info["error"] = stderr.decode()[:500]  # Limit error message length
            with open(job_file, "w") as f:
                json.dump(job_info, f)
    
    except Exception as e:
        logger.error(f"Exception during extraction for job {job_id}: {str(e)}")
        # Update job status with error
        job_file = UPLOAD_PATH / job_id / "job.json"
        if job_file.exists():
            with open(job_file) as f:
                job_info = json.load(f)
            job_info["status"] = "failed"
            job_info["error"] = str(e)[:500]
            with open(job_file, "w") as f:
                json.dump(job_info, f)

@app.get("/api/v1/extractions/{job_id}")
async def get_job_status(job_id: str):
    """Get extraction job status"""
    job_file = UPLOAD_PATH / job_id / "job.json"
    if not job_file.exists():
        raise HTTPException(status_code=404, detail="Job not found")
    
    with open(job_file) as f:
        job_info = json.load(f)
    
    # Check if results exist
    results_dir = RESULTS_PATH / job_id
    if results_dir.exists() and ((results_dir / "metadata.json").exists() or (results_dir / "ai_extraction_metadata.json").exists()):
        job_info["status"] = "completed"
        job_info["progress"] = 100
        
        # Load results metadata - try both naming patterns
        ai_metadata_path = results_dir / "ai_extraction_metadata.json"
        metadata_path = results_dir / "metadata.json"
        
        if ai_metadata_path.exists():
            with open(ai_metadata_path) as f:
                metadata = json.load(f)
            # Convert AI metadata structure to standard format
            if "extraction_info" in metadata:
                metadata["grid"] = metadata["extraction_info"].get("grid", {})
        elif metadata_path.exists():
            with open(metadata_path) as f:
                metadata = json.load(f)
        else:
            metadata = {}
            
        # Construct proper result structure for frontend
        icons = []
        grid_rows = metadata.get("grid", {}).get("rows", 3)
        grid_cols = metadata.get("grid", {}).get("cols", 3)
        
        # Generate icon entries based on grid
        icons_dir = results_dir / "icons"
        if icons_dir.exists():
            for r in range(grid_rows):
                for c in range(grid_cols):
                    # Try both naming patterns
                    icon_name = f"icon_r{r+1:02d}_c{c+1:02d}"
                    ai_icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}"
                    
                    icon_path = icons_dir / f"{icon_name}.png"
                    ai_icon_path = icons_dir / f"{ai_icon_name}.png"
                    
                    # Check which naming pattern exists
                    if ai_icon_path.exists():
                        # Use AI icon naming
                        actual_icon_name = ai_icon_name
                    elif icon_path.exists():
                        # Use regular icon naming
                        actual_icon_name = icon_name
                    else:
                        continue
                    
                    icons.append({
                        "name": icon_name,  # Keep standard name for frontend compatibility
                        "position": {"row": r, "col": c},  # Frontend expects 0-indexed
                        "downloadUrls": {
                            "png": f"http://localhost:3000/api/v1/storage/local/results/{job_id}/icons/{actual_icon_name}.png"
                        }
                    })
            
        # Get background info from AI metadata
        background = metadata.get("ai_background_analysis", metadata.get("background", {}))
        bg_colors = background.get("dominant_colors", [[255, 255, 255]])
        bg_color = bg_colors[0] if bg_colors else [255, 255, 255]
        
        job_info["result"] = {
            "jobId": job_id,
            "gridInfo": {
                "rows": grid_rows,
                "cols": grid_cols,
                "detectedBackground": {
                    "color": f"rgb({bg_color[0]}, {bg_color[1]}, {bg_color[2]})",
                    "type": background.get("type", "unknown")
                }
            },
            "icons": icons,
            "downloadUrls": {
                "zipAll": f"/api/v1/extractions/{job_id}/download"
            }
        }
    
    # Return in the format expected by frontend
    return {
        "jobId": job_id,
        "status": job_info["status"],
        "progress": job_info.get("progress", 0),
        "createdAt": job_info.get("created_at"),
        "updatedAt": datetime.utcnow().isoformat(),
        "error": job_info.get("error")
    }

@app.get("/api/v1/extractions/{job_id}/results")
async def get_job_results(job_id: str):
    """Get extraction results in the format expected by frontend"""
    job_file = UPLOAD_PATH / job_id / "job.json"
    if not job_file.exists():
        raise HTTPException(status_code=404, detail="Job not found")
    
    with open(job_file) as f:
        job_info = json.load(f)
    
    if job_info.get("status") != "completed":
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
        # Convert AI metadata structure to standard format
        if "extraction_info" in metadata:
            metadata["grid"] = metadata["extraction_info"].get("grid", {})
    elif metadata_path.exists():
        with open(metadata_path) as f:
            metadata = json.load(f)
    else:
        raise HTTPException(status_code=404, detail="Metadata not found")
    
    # Construct proper result structure for frontend
    icons = []
    grid_rows = metadata.get("grid", {}).get("rows", 3)
    grid_cols = metadata.get("grid", {}).get("cols", 3)
    
    # Generate icon entries based on grid
    icons_dir = results_dir / "icons"
    if icons_dir.exists():
        for r in range(grid_rows):
            for c in range(grid_cols):
                # Try both naming patterns
                icon_name = f"icon_r{r+1:02d}_c{c+1:02d}"
                ai_icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}"
                
                icon_path = icons_dir / f"{icon_name}.png"
                ai_icon_path = icons_dir / f"{ai_icon_name}.png"
                
                # Check which naming pattern exists
                if ai_icon_path.exists():
                    # Use AI icon naming
                    actual_icon_name = ai_icon_name
                    actual_icon_path = ai_icon_path
                elif icon_path.exists():
                    # Use regular icon naming
                    actual_icon_name = icon_name
                    actual_icon_path = icon_path
                else:
                    continue
                
                icons.append({
                    "name": icon_name,  # Keep standard name for frontend compatibility
                    "position": {"row": r, "col": c},  # Frontend expects 0-indexed
                    "downloadUrls": {
                        "png": f"http://localhost:3000/api/v1/storage/local/results/{job_id}/icons/{actual_icon_name}.png"
                    }
                })
    
    # Get background info from AI metadata
    background = metadata.get("ai_background_analysis", metadata.get("background", {}))
    bg_colors = background.get("dominant_colors", [[255, 255, 255]])
    bg_color = bg_colors[0] if bg_colors else [255, 255, 255]
    
    return {
        "jobId": job_id,
        "status": "completed",
        "gridInfo": {
            "rows": grid_rows,
            "cols": grid_cols,
            "detectedBackground": {
                "color": f"rgb({bg_color[0]}, {bg_color[1]}, {bg_color[2]})",
                "type": background.get("type", "unknown")
            }
        },
        "icons": icons,
        "downloadUrls": {
            "zipAll": f"/api/v1/extractions/{job_id}/download"
        }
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
    ai_showcase_path = results_dir / "ai_showcase.png" 
    
    if ai_showcase_path.exists():
        return FileResponse(ai_showcase_path, media_type="image/png", filename=f"{job_id}_ai_showcase.png")
    elif showcase_path.exists():
        return FileResponse(showcase_path, media_type="image/png", filename=f"{job_id}_showcase.png")
    
    raise HTTPException(status_code=404, detail="No results available")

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
    
    # Extract filename from path
    filename = Path(file_path).name
    
    # Return with proper headers for download and cross-origin access
    return FileResponse(
        full_path, 
        media_type=content_type,
        filename=filename,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Cache-Control": "public, max-age=3600",
            "Content-Disposition": f"attachment; filename=\"{filename}\""
        }
    )

@app.get("/api/v1/extractions/{job_id}/icons/{icon_name}")
async def download_icon(job_id: str, icon_name: str):
    """Download a specific icon"""
    icon_path = RESULTS_PATH / job_id / "icons" / icon_name
    if not icon_path.exists() or not icon_path.is_file():
        raise HTTPException(status_code=404, detail="Icon not found")
    
    return FileResponse(
        icon_path,
        media_type="image/png",
        filename=icon_name,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Cache-Control": "public, max-age=3600"
        }
    )

@app.get("/api/v1/extractions/{job_id}/analysis")
async def get_analysis(job_id: str):
    """Get AI background analysis results"""
    results_dir = RESULTS_PATH / job_id
    if not results_dir.exists():
        raise HTTPException(status_code=404, detail="Results not found")
    
    # Load AI metadata
    ai_metadata_path = results_dir / "ai_extraction_metadata.json"
    if ai_metadata_path.exists():
        with open(ai_metadata_path) as f:
            metadata = json.load(f)
        
        return {
            "jobId": job_id,
            "backgroundAnalysis": metadata.get("ai_background_analysis", {}),
            "qualityMetrics": metadata.get("ai_quality_metrics", {}),
            "processingInfo": metadata.get("extraction_info", {})
        }
    
    raise HTTPException(status_code=404, detail="AI analysis not found")

@app.get("/api/v1/capabilities")
async def get_capabilities():
    """Get API capabilities"""
    return {
        "version": "3.1.0",
        "features": {
            "ai_background_removal": True,
            "black_background_support": True,
            "custom_grid_lines": True,
            "auto_grid_detection": True,
            "quality_levels": ["fast", "balanced", "high_quality", "ultra"],
            "output_formats": ["png"],
            "batch_processing": False
        },
        "defaults": {
            "ai_quality": "ultra",
            "grid_size": "auto"
        }
    }

# Mount static files for any UI needs
if Path("static").exists():
    app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)