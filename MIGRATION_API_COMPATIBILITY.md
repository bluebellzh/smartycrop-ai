# API Compatibility Guide for Migration

This guide ensures the production API maintains exact compatibility with the lite version.

## Endpoint Preservation

### 1. Main Processing Endpoint

**Current Lite Implementation:**
```python
@app.post("/api/v1/extractions/")
async def create_extraction(
    file: UploadFile = File(...),
    mode: str = Form("icon"),
    grid_rows: int = Form(None),
    grid_cols: int = Form(None),
    custom_grid_lines: str = Form(None),
    background: BackgroundWorker = Depends(BackgroundWorker)
):
    # Returns: {"jobId": "uuid", "status": "processing"}
```

**Production Implementation (Must Match):**
```python
@router.post("/api/v1/extractions/", response_model=JobCreatedResponse)
async def create_extraction(
    file: UploadFile = File(...),
    mode: str = Form("icon"),  # Keep string type for compatibility
    grid_rows: Optional[int] = Form(None),
    grid_cols: Optional[int] = Form(None),
    custom_grid_lines: Optional[str] = Form(None),  # JSON string
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    # CRITICAL: Return exact same format
    job_id = str(uuid4())
    
    # Start processing
    background_tasks.add_task(
        process_extraction,
        job_id, 
        await file.read(),
        mode,
        grid_rows,
        grid_cols,
        custom_grid_lines
    )
    
    return {
        "jobId": job_id,  # camelCase!
        "status": "processing"
    }
```

### 2. Job Status Endpoint

**Current Response Format:**
```json
{
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "completed",
    "progress": 100,
    "createdAt": "2024-01-15T10:30:00Z",
    "updatedAt": "2024-01-15T10:31:00Z",
    "error": null
}
```

**Production Must Maintain:**
```python
class JobStatusResponse(BaseModel):
    jobId: str  # Not job_id!
    status: str
    progress: int
    createdAt: datetime
    updatedAt: datetime
    error: Optional[str] = None
    
    class Config:
        # Ensure camelCase in JSON
        alias_generator = to_camel
        populate_by_name = True
```

### 3. Results Endpoint

**Current Format:**
```json
{
    "jobId": "...",
    "status": "completed",
    "gridInfo": {
        "rows": 5,
        "cols": 5,
        "totalIcons": 25
    },
    "icons": [
        {
            "name": "icon_r1_c1.png",
            "position": {"row": 1, "col": 1},
            "downloadUrls": {
                "png": "/api/v1/storage/local/results/.../icon_r1_c1.png",
                "svg": null
            }
        }
    ],
    "downloadUrls": {
        "zip": "/api/v1/extractions/.../download",
        "showcase": "/api/v1/storage/local/results/.../showcase.png"
    }
}
```

### 4. Background Application

**Current Implementation:**
```python
@app.post("/api/v1/extractions/apply-background")
async def apply_background(
    job_id: str = Form(...),
    background_type: str = Form(...),
    background_value: str = Form(None),
    gradient_start: str = Form(None),
    gradient_end: str = Form(None),
    gradient_direction: str = Form(None),
    pattern_type: str = Form(None),
    image_url: str = Form(None),
    image_blur: int = Form(None)
):
    # Returns: {"jobId": "new-uuid", "status": "processing"}
```

## WebSocket Compatibility

### Message Format
```javascript
// Current lite WebSocket messages
{
    "job_id": "...",
    "status": "processing",
    "progress": 35,
    "stage": "Detecting grid layout..."
}
```

**Production Must Send:**
```python
async def send_progress(websocket: WebSocket, job_id: str, 
                       progress: int, stage: str):
    await websocket.send_json({
        "job_id": job_id,  # underscore, not camelCase
        "status": "processing",
        "progress": progress,
        "stage": stage
    })
```

## File Naming Conventions

### Icon Files
- Pattern: `icon_r{row}_c{col}.png`
- Row/col start at 1, not 0
- Leading zeros not used

### Directory Structure
```
results/{job_id}/
├── metadata.json
├── ai_extraction_metadata.json  # Optional
├── showcase.png
└── icons/
    ├── icon_r1_c1.png
    ├── icon_r1_c2.png
    └── ...
```

## Progress Stages

Must use exact same stages and percentages:

```python
PROGRESS_STAGES = {
    "icon": [
        (10, "Analyzing image structure..."),
        (20, "Preparing for AI processing..."),
        (35, "Detecting grid layout..."),
        (50, "Processing with AI model..."),
        (70, "Extracting individual icons..."),
        (85, "Generating showcase..."),
        (90, "Preparing downloads..."),
        (100, "Processing complete!")
    ],
    "portrait": [
        (10, "Analyzing portrait image..."),
        (30, "Detecting subject..."),
        (50, "Removing background..."),
        (70, "Refining edges..."),
        (90, "Finalizing image..."),
        (100, "Portrait processing complete!")
    ],
    "object": [
        (10, "Analyzing image content..."),
        (30, "Detecting objects..."),
        (50, "Segmenting objects..."),
        (70, "Extracting objects..."),
        (90, "Preparing results..."),
        (100, "Object extraction complete!")
    ]
}
```

## Error Response Format

```python
# Current lite error format
raise HTTPException(
    status_code=400,
    detail="HEIC format requires pillow-heif to be installed"
)

# Production must match
class ErrorResponse(BaseModel):
    detail: str  # Single string, not nested object
```

## CORS Configuration

```python
# Must allow same origins as lite
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Metadata Files

### metadata.json Format
```json
{
    "grid_info": {
        "rows": 5,
        "cols": 5,
        "total_icons": 25
    },
    "icons": [
        {
            "name": "icon_r1_c1.png",
            "row": 1,
            "col": 1,
            "path": "icons/icon_r1_c1.png"
        }
    ],
    "processing_info": {
        "mode": "icon",
        "timestamp": "2024-01-15T10:30:00Z"
    }
}
```

### ai_extraction_metadata.json Format
```json
{
    "detected_grid": {
        "rows": 5,
        "cols": 5
    },
    "confidence_scores": {},
    "processing_params": {
        "quality_mode": "balanced",
        "enhance_edges": true
    }
}
```

## Testing Compatibility

Use this script to verify API compatibility:

```python
import requests
import json

def test_api_compatibility(lite_url, prod_url):
    """Compare responses from lite and production APIs"""
    
    # Test endpoints
    endpoints = [
        ("GET", "/health"),
        ("POST", "/api/v1/extractions/"),
        ("GET", "/api/v1/extractions/{job_id}"),
        ("GET", "/api/v1/extractions/{job_id}/results"),
    ]
    
    for method, endpoint in endpoints:
        # Make requests to both
        lite_response = make_request(lite_url + endpoint, method)
        prod_response = make_request(prod_url + endpoint, method)
        
        # Compare response structure
        assert_same_structure(lite_response, prod_response)
        
        # Check field names (should be camelCase)
        assert_camel_case_fields(prod_response)
        
    print("✅ API compatibility verified!")
```

## Common Pitfalls to Avoid

1. **Field Naming**: Frontend expects camelCase, not snake_case
2. **Status Values**: Must be exact strings: "processing", "completed", "failed"
3. **Progress**: Integer 0-100, not float
4. **Timestamps**: ISO format with timezone
5. **File Paths**: Must be accessible via static serving
6. **WebSocket**: Different field naming than REST API
7. **Error Format**: Simple string in "detail" field

## Validation Commands

```bash
# Compare API responses
diff <(curl -s localhost:8080/api/v1/health) \
     <(curl -s localhost:8000/api/v1/health)

# Test file upload compatibility
curl -X POST -F "file=@test.png" -F "mode=icon" \
     localhost:8000/api/v1/extractions/

# Verify WebSocket format
wscat -c ws://localhost:8000/ws
```

Remember: The frontend should work without ANY modifications when pointing to the production API.