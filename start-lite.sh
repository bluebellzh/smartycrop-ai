#!/bin/bash
# Start script for Icon Extractor Lite Version (No S3/Heavy Dependencies)

echo "🚀 Starting Icon Extractor - Lite Version"
echo "=========================================="

# Stop any existing services first
echo "🧹 Cleaning up any existing services..."
pkill -f "python lite_api" 2>/dev/null || true
pkill -f "npm run dev" 2>/dev/null || true
sleep 2

# Check if we're in the right directory
if [ ! -f "perfect-icon-extractor.py" ]; then
    echo "❌ Error: Please run this script from the iconExtractor directory"
    exit 1
fi

# Create necessary directories
echo "📁 Creating storage directories..."
mkdir -p storage
mkdir -p data
mkdir -p logs

# Install Python dependencies if needed
if [ ! -d "venv" ]; then
    echo "🐍 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Always activate the virtual environment
echo "🐍 Activating virtual environment..."
source venv/bin/activate || { echo "❌ Failed to activate virtual environment"; exit 1; }

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install --upgrade pip
    
    # Install from requirements files in order of preference
    if [ -f "requirements-enhanced.txt" ]; then
        echo "📦 Installing enhanced dependencies with HEIC support..."
        pip install -r requirements-enhanced.txt
    elif [ -f "requirements-lite.txt" ]; then
        pip install -r requirements-lite.txt
    else
        pip install fastapi uvicorn[standard] pillow numpy opencv-python-headless scipy scikit-learn
        pip install aiofiles sqlalchemy aiosqlite pydantic python-multipart python-jose[cryptography]
        pip install httpx pytest pytest-asyncio
    fi
else
    echo "✅ Dependencies already installed"
    # Check for HEIC support
    if ! python -c "import pillow_heif" 2>/dev/null; then
        echo "📦 Installing HEIC support..."
        pip install pillow-heif
    fi
fi

# Set environment variables for lite mode
export STORAGE_BACKEND=local
export LOCAL_STORAGE_PATH=./storage
export DATABASE_URL=sqlite+aiosqlite:///./data/iconextractor.db
export CELERY_BROKER_URL=filesystem://
export CELERY_RESULT_BACKEND=file:///tmp/celery_results
export RATE_LIMIT_ENABLED=false
export PROMETHEUS_ENABLED=false
export SECRET_KEY=${SECRET_KEY:-your-secret-key-change-this}
export API_BASE_URL=${API_BASE_URL:-http://localhost:8000}
export PYTHONPATH=$PWD:$PYTHONPATH

# Initialize database
echo "🗄️ Initializing database..."
# For lite version, we'll create a simple init script instead of using alembic
python -c "
import sqlite3
conn = sqlite3.connect('./data/iconextractor.db')
cursor = conn.cursor()

# Create basic tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    progress INTEGER DEFAULT 0,
    input_file TEXT,
    output_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS api_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE NOT NULL,
    name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# Insert a default API key for development
cursor.execute('''
INSERT OR IGNORE INTO api_keys (key, name) VALUES ('ik_dev_test_key_12345678901234567890', 'Development Key')
''')

conn.commit()
conn.close()
print('✅ Database initialized')
"

# Start services
echo ""
echo "📦 Starting services..."
echo "======================================"
echo "✅ Storage: Local filesystem (./storage)"
echo "✅ Database: SQLite (./data/iconextractor.db)"
echo "✅ Rate Limiting: Disabled"
echo "✅ S3: Not required"
echo "======================================"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $(jobs -p) 2>/dev/null
    deactivate 2>/dev/null
    exit 0
}

trap cleanup EXIT INT TERM

# Create a minimal FastAPI app for lite version
echo "📝 Creating lite API server..."

# Create api directory structure if it doesn't exist
mkdir -p api/app/core
mkdir -p api/app/services

# Create a minimal settings file
cat > api/app/core/settings.py << 'EOF'
from pydantic import BaseSettings
import os

class Settings(BaseSettings):
    storage_backend: str = os.getenv("STORAGE_BACKEND", "local")
    local_storage_path: str = os.getenv("LOCAL_STORAGE_PATH", "./storage")
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-this")
    database_url: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/iconextractor.db")
    
    class Config:
        env_file = ".env"

settings = Settings()
EOF

cat > lite_api.py << 'EOF'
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
EOF

# Create the AI processing simulator if it doesn't exist
if [ ! -f "simulate_ai_processing.py" ]; then
    echo "📝 Creating AI processing simulator..."
    cat > simulate_ai_processing.py << 'SIMULATOR_EOF'
#!/usr/bin/env python3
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
    
    # Create output with transparent background first
    # Create a simple mask (oval for portrait)
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw an oval in the center
    width, height = img.size
    margin = min(width, height) // 4
    draw.ellipse([margin, margin // 2, width - margin, height - margin // 2], fill=255)
    
    # Create new image with transparency
    output_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
    output_img.paste(img, (0, 0), mask)
    
    # Save result with transparent background
    output_path.mkdir(parents=True, exist_ok=True)
    result_path = output_path / "background_replaced.png"
    output_img.save(result_path)
    
    # Create metadata
    metadata = {
        "mode": "background",
        "input_size": list(img.size),
        "output_file": str(result_path.name),
        "has_transparency": True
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
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        return 1
    
    if args.mode == "portrait":
        simulate_portrait_removal(input_path, output_path)
    elif args.mode == "object":
        simulate_object_segmentation(input_path, output_path)
    elif args.mode == "background":
        simulate_background_replacement(input_path, output_path, args.background)
    
    return 0

if __name__ == "__main__":
    exit(main())
SIMULATOR_EOF
    chmod +x simulate_ai_processing.py
fi

# Start the API server
echo "🌐 Starting API server on http://localhost:8000"
# Use the enhanced API for multi-mode support, fallback to fixed, then generated
if [ -f "lite_api_enhanced.py" ]; then
    echo "✨ Using enhanced API with multi-mode support"
    python lite_api_enhanced.py &
elif [ -f "lite_api_fixed.py" ]; then
    python lite_api_fixed.py &
else
    python lite_api.py &
fi
API_PID=$!

# Wait for API to be ready
echo "⏳ Waiting for API to start..."
for i in {1..30}; do
    if curl -s http://localhost:8000/health >/dev/null 2>&1; then
        echo "✅ API is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ API failed to start after 30 seconds"
        exit 1
    fi
    sleep 1
done

# Skip Celery worker for lite version (using subprocess instead)
echo "ℹ️ Background processing enabled (lite mode)"

# Start the frontend (if available)
if [ -d "frontend" ] && command -v npm >/dev/null 2>&1; then
    echo "⚛️ Starting frontend on http://localhost:3000"
    cd frontend
    
    # Install dependencies if needed
    if [ ! -d "node_modules" ]; then
        echo "📦 Installing frontend dependencies..."
        npm install
    fi
    
    # Create .env.local for lite version
    cat > .env.local << EOF
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_WS_BASE_URL=
VITE_DEMO_MODE=false
VITE_DISABLE_WEBSOCKET=true
EOF
    echo "📝 Created frontend configuration (WebSocket disabled for lite version)"
    
    # Start frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
else
    echo "ℹ️ Frontend not found or npm not installed, skipping..."
    echo "💡 To use the API directly, visit http://localhost:8000/docs"
fi

# Print status
echo ""
echo "✨ Icon Extractor Lite is running!"
echo "======================================"
echo "🌐 API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
if [ -d "frontend" ] && [ -n "$FRONTEND_PID" ]; then
    echo "⚛️ Frontend: http://localhost:3000"
fi
echo "📁 Storage: ./storage"
echo "🗄️ Database: ./data/iconextractor.db"
echo ""
echo "📝 Test with curl:"
echo "curl -X POST http://localhost:8000/api/v1/extractions/ \\"
echo "  -F 'file=@icons.jpeg' \\"
echo "  -F 'grid_rows=3' \\"
echo "  -F 'grid_cols=4'"
echo "======================================"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Keep script running
wait