# Backend Implementation Plan for Multi-Mode Image Processing

## Overview

Transform the existing icon extraction backend to support multiple image processing modes: Icon Extraction, Portrait Removal, Object Segmentation, and Background Replacement.

## Phase 1: Foundation (Week 1)

### 1.1 Update Data Models

```python
# models.py
from enum import Enum

class ProcessingMode(str, Enum):
    ICON_EXTRACTION = "icon"
    PORTRAIT_REMOVAL = "portrait"
    OBJECT_SEGMENTATION = "object"
    BACKGROUND_REPLACE = "background"

class ExtractionJob(BaseModel):
    job_id: str
    mode: ProcessingMode = ProcessingMode.ICON_EXTRACTION
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    # ... existing fields
    background_color: Optional[str] = None  # For background replacement
```

### 1.2 Update API Endpoints

```python
# main.py or routes.py
@app.post("/api/v1/extractions/")
async def create_extraction(
    file: UploadFile = File(...),
    mode: ProcessingMode = Form(ProcessingMode.ICON_EXTRACTION),
    grid_rows: Optional[int] = Form(None),
    grid_cols: Optional[int] = Form(None),
    background_color: Optional[str] = Form(None),
    export_formats: str = Form("png,svg")
):
    # Validate mode-specific parameters
    if mode == ProcessingMode.ICON_EXTRACTION:
        if not grid_rows or not grid_cols:
            raise HTTPException(400, "Grid dimensions required for icon extraction")
    elif mode == ProcessingMode.BACKGROUND_REPLACE:
        if not background_color:
            raise HTTPException(400, "Background color required for background replacement")
    
    # Create job with mode
    job = await create_job(
        file=file,
        mode=mode,
        grid_config={"rows": grid_rows, "cols": grid_cols} if grid_rows else None,
        background_color=background_color,
        export_formats=export_formats.split(",")
    )
    
    # Queue appropriate task based on mode
    if mode == ProcessingMode.ICON_EXTRACTION:
        process_icon_extraction.delay(job.job_id)
    else:
        process_ai_image.delay(job.job_id, mode.value)
    
    return job
```

### 1.3 Add File Format Support

```python
# utils/image_utils.py
from PIL import Image
import pillow_heif

# Register HEIF opener with Pillow
pillow_heif.register_heif_opener()

SUPPORTED_FORMATS = {
    'image/jpeg': ['.jpg', '.jpeg'],
    'image/png': ['.png'],
    'image/gif': ['.gif'],
    'image/webp': ['.webp'],
    'image/heic': ['.heic', '.heif'],  # Add HEIC support
    'image/heif': ['.heic', '.heif']
}

def convert_to_compatible_format(input_path: str, output_path: str):
    """Convert HEIC/HEIF to PNG for processing"""
    img = Image.open(input_path)
    img = img.convert('RGBA') if img.mode != 'RGBA' else img
    img.save(output_path, 'PNG')
    return output_path
```

## Phase 2: AI Integration (Week 2)

### 2.1 Install Required Libraries

```bash
# requirements.txt additions
rembg==2.0.50          # General background removal
onnxruntime==1.16.0    # For AI model inference
opencv-python-headless==4.8.1.78
pillow-heif==0.13.1    # HEIC support
segment-anything==1.0   # Meta's SAM for object segmentation
```

### 2.2 Create AI Processing Module

```python
# services/ai_processor.py
from rembg import remove, new_session
from PIL import Image
import numpy as np
import cv2

class AIProcessor:
    def __init__(self):
        # Initialize different models for different tasks
        self.portrait_session = new_session('u2netp')  # Best for portraits
        self.object_session = new_session('u2net')     # General objects
        
    def remove_background_portrait(self, input_path: str, output_path: str):
        """Remove background from portrait images"""
        try:
            # Open and convert HEIC if needed
            img = Image.open(input_path)
            
            # Process with portrait-optimized model
            output = remove(
                img,
                session=self.portrait_session,
                alpha_matting=True,  # Better hair details
                alpha_matting_foreground_threshold=240,
                alpha_matting_background_threshold=10,
                alpha_matting_erode_size=10
            )
            
            output.save(output_path, 'PNG')
            return output_path
            
        except Exception as e:
            logger.error(f"Portrait removal failed: {e}")
            raise
    
    def remove_background_object(self, input_path: str, output_path: str):
        """Remove background from object images"""
        try:
            img = Image.open(input_path)
            
            # Process with object-optimized model
            output = remove(
                img,
                session=self.object_session,
                alpha_matting=False,  # Better for hard edges
                only_mask=False
            )
            
            output.save(output_path, 'PNG')
            return output_path
            
        except Exception as e:
            logger.error(f"Object segmentation failed: {e}")
            raise
    
    def replace_background(self, input_path: str, output_path: str, bg_color: str):
        """Remove background and replace with solid color"""
        try:
            # Remove background first
            img = Image.open(input_path)
            img_no_bg = remove(img, session=self.object_session)
            
            # Create new background with specified color
            bg_color_rgb = tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5))
            background = Image.new('RGBA', img_no_bg.size, bg_color_rgb + (255,))
            
            # Composite the image
            background.paste(img_no_bg, (0, 0), img_no_bg)
            
            # Convert to RGB for JPEG compatibility
            if output_path.lower().endswith('.jpg'):
                background = background.convert('RGB')
            
            background.save(output_path)
            return output_path
            
        except Exception as e:
            logger.error(f"Background replacement failed: {e}")
            raise
```

### 2.3 Update Celery Tasks

```python
# tasks/processing_tasks.py
from services.ai_processor import AIProcessor

ai_processor = AIProcessor()

@celery_app.task(bind=True)
def process_ai_image(self, job_id: str, mode: str):
    """Process image with AI based on mode"""
    try:
        job = get_job(job_id)
        update_job_status(job_id, "processing", progress=10)
        
        # Get file paths
        input_path = job.file_path
        output_dir = f"storage/results/{job_id}"
        os.makedirs(output_dir, exist_ok=True)
        
        # Convert HEIC to PNG if needed
        if input_path.lower().endswith(('.heic', '.heif')):
            converted_path = os.path.join(output_dir, 'converted.png')
            input_path = convert_to_compatible_format(input_path, converted_path)
            update_job_status(job_id, "processing", progress=20)
        
        # Process based on mode
        output_path = os.path.join(output_dir, f'processed.png')
        
        if mode == ProcessingMode.PORTRAIT_REMOVAL:
            update_job_status(job_id, "processing", progress=30, 
                            message="Detecting portrait...")
            ai_processor.remove_background_portrait(input_path, output_path)
            
        elif mode == ProcessingMode.OBJECT_SEGMENTATION:
            update_job_status(job_id, "processing", progress=30,
                            message="Segmenting object...")
            ai_processor.remove_background_object(input_path, output_path)
            
        elif mode == ProcessingMode.BACKGROUND_REPLACE:
            update_job_status(job_id, "processing", progress=30,
                            message="Replacing background...")
            bg_color = job.background_color or "#FFFFFF"
            ai_processor.replace_background(input_path, output_path, bg_color)
        
        update_job_status(job_id, "processing", progress=90,
                        message="Finalizing...")
        
        # Generate result metadata
        result = {
            "processedImage": {
                "path": output_path,
                "downloadUrl": f"/api/v1/download/{job_id}/processed.png"
            },
            "originalImage": {
                "path": job.file_path,
                "downloadUrl": f"/api/v1/download/{job_id}/original"
            }
        }
        
        # Save result
        save_job_result(job_id, result)
        update_job_status(job_id, "completed", progress=100)
        
    except Exception as e:
        logger.error(f"AI processing failed for job {job_id}: {e}")
        update_job_status(job_id, "failed", error=str(e))
        raise
```

## Phase 3: Optimization & Quality (Week 3)

### 3.1 Add Quality Options

```python
class ProcessingQuality(str, Enum):
    DRAFT = "draft"      # Fast, lower quality
    STANDARD = "standard" # Balanced
    HIGH = "high"        # Best quality, slower

# In AI processor
def get_model_for_quality(quality: ProcessingQuality, mode: ProcessingMode):
    if mode == ProcessingMode.PORTRAIT_REMOVAL:
        return {
            ProcessingQuality.DRAFT: 'u2net_human_seg',
            ProcessingQuality.STANDARD: 'u2netp',
            ProcessingQuality.HIGH: 'silueta'  # If available
        }[quality]
    # ... etc
```

### 3.2 Add Edge Refinement

```python
def refine_edges(mask: np.ndarray, mode: str = 'smooth') -> np.ndarray:
    """Refine mask edges for better quality"""
    if mode == 'smooth':
        # Gaussian blur for smoother edges
        kernel = cv2.getGaussianKernel(5, 1)
        mask = cv2.filter2D(mask, -1, kernel)
    elif mode == 'feather':
        # Feather edges
        mask = cv2.GaussianBlur(mask, (21, 21), 11)
    
    return mask
```

### 3.3 Batch Processing Support

```python
@celery_app.task
def process_batch_ai(job_ids: List[str], mode: str):
    """Process multiple images in batch"""
    # Warm up model once
    ai_processor = AIProcessor()
    
    for job_id in job_ids:
        process_ai_image.apply_async(args=[job_id, mode])
```

## Phase 4: Testing & Deployment (Week 4)

### 4.1 Add Tests

```python
# tests/test_ai_processing.py
def test_portrait_removal():
    # Test with sample portrait
    result = ai_processor.remove_background_portrait(
        "tests/samples/portrait.jpg",
        "tests/output/portrait_no_bg.png"
    )
    assert os.path.exists(result)
    
    # Verify transparency
    img = Image.open(result)
    assert img.mode == 'RGBA'
    assert has_transparency(img)

def test_heic_support():
    # Test HEIC conversion
    result = convert_to_compatible_format(
        "tests/samples/photo.heic",
        "tests/output/converted.png"
    )
    assert os.path.exists(result)
```

### 4.2 Performance Monitoring

```python
# Add metrics
from prometheus_client import Histogram, Counter

ai_processing_time = Histogram(
    'ai_processing_duration_seconds',
    'Time spent processing image with AI',
    ['mode', 'quality']
)

ai_processing_errors = Counter(
    'ai_processing_errors_total',
    'Total number of AI processing errors',
    ['mode', 'error_type']
)
```

## Migration Steps

1. **Deploy with feature flag**:
   ```python
   ENABLE_NEW_MODES = os.getenv('ENABLE_NEW_MODES', 'false') == 'true'
   ```

2. **Roll out gradually**:
   - Week 1: Deploy icon extraction only (existing)
   - Week 2: Enable portrait removal for beta users
   - Week 3: Enable all modes for beta users
   - Week 4: General availability

3. **Database migration**:
   ```sql
   ALTER TABLE extraction_jobs ADD COLUMN mode VARCHAR(20) DEFAULT 'icon';
   ALTER TABLE extraction_jobs ADD COLUMN background_color VARCHAR(7);
   ```

## Error Handling

```python
class AIProcessingError(Exception):
    """Custom exception for AI processing errors"""
    pass

def handle_ai_error(e: Exception, job_id: str):
    if "CUDA out of memory" in str(e):
        # Retry with CPU
        return process_with_cpu(job_id)
    elif "cannot identify image file" in str(e):
        # Try format conversion
        return convert_and_retry(job_id)
    else:
        # Log and fail
        logger.error(f"Unhandled AI error: {e}")
        raise AIProcessingError(f"AI processing failed: {e}")
```

## Resource Requirements

- **GPU**: Recommended for production (NVIDIA GPU with 4GB+ VRAM)
- **CPU**: Fallback option (slower but works)
- **Memory**: 8GB minimum, 16GB recommended
- **Storage**: 100GB for models and temporary files

## Monitoring & Alerts

1. **Success rate by mode**
2. **Processing time by mode and quality**
3. **Queue depth**
4. **Memory usage**
5. **Model load time**

## Security Considerations

1. **File validation**: Check file headers, not just extensions
2. **Size limits**: Different limits per mode
3. **Rate limiting**: Stricter for AI modes (more resource intensive)
4. **Sandboxing**: Run AI processing in isolated containers