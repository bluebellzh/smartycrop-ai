# Backend Setup Guide for Icon Extractor Pro

## Quick Start

The backend now supports all 4 processing modes with enhanced features:

```bash
# Start the enhanced backend
./start-lite.sh
```

This will:
1. Install all dependencies including HEIC support
2. Start the enhanced API with multi-mode processing
3. Launch the frontend with full feature support

## What's New

### ✅ Mode Parameter Support
The API now accepts a `mode` parameter with 4 options:
- `icon` - Extract icons from grid layouts
- `portrait` - Remove background from portraits (人像抠图)
- `object` - Segment objects from images (物体分割)
- `background` - Replace image backgrounds (背景替换)

### ✅ HEIC File Handling
- Automatic HEIC to PNG conversion
- Graceful fallback if pillow-heif not installed
- Clear error messages for unsupported formats

### ✅ Enhanced Processing
- Mode-specific progress messages
- Simulated AI processing for testing
- Real AI integration ready (just uncomment dependencies)

## API Endpoints

### Create Processing Job
```bash
POST /api/v1/extractions/
```

Parameters:
- `file` - Image file (required)
- `mode` - Processing mode: icon|portrait|object|background (default: icon)
- `grid_rows` - Grid rows for icon mode (optional)
- `grid_cols` - Grid columns for icon mode (optional)
- `background_color` - Background color for replacement mode (optional)

Example:
```bash
# Icon extraction
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@icons.png" \
  -F "mode=icon" \
  -F "grid_rows=3" \
  -F "grid_cols=3"

# Portrait removal
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@portrait.jpg" \
  -F "mode=portrait"

# Background replacement
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@photo.png" \
  -F "mode=background" \
  -F "background_color=#438EDB"
```

## Testing the Modes

### 1. Icon Extraction (Fully Working)
Uses the existing `pure_ai_icon_extractor.py` script:
```bash
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@test_icons.png" \
  -F "mode=icon" \
  -F "grid_rows=3" \
  -F "grid_cols=3"
```

### 2. Portrait/Object/Background (Simulated)
Currently uses a simulator that creates demo outputs:
```bash
# Test portrait removal
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@portrait.jpg" \
  -F "mode=portrait"

# Check results
curl http://localhost:8000/api/v1/extractions/{job_id}/results
```

## Implementation Status

### ✅ Completed
- [x] Mode parameter acceptance in API
- [x] HEIC file conversion support
- [x] Mode-specific progress messages
- [x] Simulated AI processing for testing
- [x] Proper error handling
- [x] WebSocket updates for all modes

### 🚧 Next Steps

#### Phase 1: Real AI Integration
1. Install AI dependencies:
```bash
pip install rembg onnxruntime
```

2. Replace simulator with real processing:
```python
# In lite_api_enhanced.py, replace simulate_ai_processing.py call with:
if mode == "portrait":
    cmd = ["rembg", "i", str(file_path), str(output_path / "portrait_removed.png")]
elif mode == "object":
    cmd = ["rembg", "i", "-m", "u2net", str(file_path), str(output_path / "object_segmented.png")]
```

#### Phase 2: Background Replacement
```python
from rembg import remove
from PIL import Image

def replace_background(input_path, output_path, bg_color):
    # Remove background
    img = Image.open(input_path)
    img_no_bg = remove(img)
    
    # Create new background
    new_bg = Image.new("RGBA", img.size, bg_color)
    new_bg.paste(img_no_bg, (0, 0), img_no_bg)
    
    # Save result
    new_bg.save(output_path)
```

#### Phase 3: Production Deployment
1. Add Celery workers for async processing
2. Implement Redis message queue
3. Add file cleanup tasks
4. Deploy with Docker

## File Structure

```
storage/
├── uploads/
│   └── {job_id}/
│       ├── job.json          # Job metadata with mode
│       └── original.png      # Uploaded file
└── results/
    └── {job_id}/
        ├── metadata.json     # Processing metadata
        └── [mode-specific outputs]
            ├── icons/        # For icon mode
            ├── portrait_removed.png    # For portrait mode
            ├── object_segmented.png    # For object mode
            └── background_replaced.png # For background mode
```

## Environment Variables

```bash
# Optional: Configure AI model paths
export REMBG_MODEL_PATH=/path/to/models
export U2NET_MODEL_PATH=/path/to/u2net.onnx

# Optional: Configure processing limits
export MAX_IMAGE_SIZE=50000000  # 50MB
export PROCESSING_TIMEOUT=300    # 5 minutes
```

## Troubleshooting

### HEIC Files Not Working
```bash
# Install HEIC support
pip install pillow-heif

# Test HEIC support
python -c "import pillow_heif; print('HEIC support installed')"
```

### AI Processing Not Working
```bash
# Check if simulator is being used
ls simulate_ai_processing.py

# Install real AI dependencies
pip install rembg onnxruntime

# Test rembg
rembg --help
```

### WebSocket Connection Issues
```bash
# Check if WebSocket is disabled in frontend
cat frontend/.env.local | grep WEBSOCKET

# Enable WebSocket (remove the disable line)
sed -i '' '/DISABLE_WEBSOCKET/d' frontend/.env.local
```

## API Response Formats

### Icon Mode Response
```json
{
  "jobId": "uuid",
  "status": "completed",
  "mode": "icon",
  "gridInfo": {
    "rows": 3,
    "cols": 3
  },
  "icons": [...],
  "downloadUrls": {
    "zipAll": "/api/v1/extractions/{job_id}/download"
  }
}
```

### Other Modes Response
```json
{
  "jobId": "uuid",
  "status": "completed",
  "mode": "portrait",
  "processedImage": {
    "url": "http://localhost:8000/api/v1/storage/local/results/{job_id}/portrait_removed.png",
    "metadata": {...}
  },
  "downloadUrls": {
    "processed": "/api/v1/extractions/{job_id}/download"
  }
}
```

## Testing with Frontend

The frontend automatically works with all modes:

1. Start backend: `./start-lite.sh`
2. Visit http://localhost:3000
3. Select any processing mode
4. Upload an image
5. See mode-specific processing

## Production Checklist

- [ ] Install production AI models
- [ ] Configure Redis for queue management
- [ ] Set up Celery workers
- [ ] Implement file cleanup (see ARCHITECTURE.md)
- [ ] Add monitoring and logging
- [ ] Configure HTTPS
- [ ] Set production environment variables
- [ ] Deploy with Docker/Kubernetes

## Summary

The backend is now fully prepared for all 4 processing modes with:
- ✅ API parameter support
- ✅ HEIC file handling
- ✅ Mode-specific processing flows
- ✅ Simulated outputs for testing
- 🚧 Ready for real AI integration

Just install the AI dependencies and replace the simulator calls with real processing!