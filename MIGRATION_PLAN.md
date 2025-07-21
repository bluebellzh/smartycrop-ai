# Migration Plan: Icon Extractor Lite to Production (Stateless Architecture)

## Overview

This document outlines the migration strategy from the current lite version to a production-ready stateless architecture that processes images without persistent storage.

## Architecture Changes

### Current Lite Architecture
- Single process with local file storage
- SQLite for job tracking
- Synchronous processing
- Files saved to `./storage/` directory
- No automatic cleanup

### Target Production Architecture (Stateless)
- Multi-process with temporary file handling
- PostgreSQL for job metadata only
- Redis for caching and task queue
- Celery workers for async processing
- Automatic cleanup via context managers
- Streaming responses for immediate delivery

## Key Design Decisions

1. **No Persistent Storage**: Process and deliver results immediately
2. **Temporary Processing**: Use system temp directories with automatic cleanup
3. **Result Delivery**: Stream ZIP files directly to clients
4. **Caching**: Optional Redis-based short-term cache for repeated requests
5. **Job Tracking**: PostgreSQL stores only metadata, not file references
6. **Three Processing Modes**: ICON (grid extraction), PORTRAIT (people), OBJECT (any object)
7. **Unified Background Replacement**: All modes support transparent, colors, blur options

## Migration Steps

### Phase 1: Infrastructure Setup

#### 1.1 Database Migration
```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database
createdb iconextractor_prod

# Run migrations
alembic upgrade head
```

#### 1.2 Redis Setup
```bash
# Install Redis
sudo apt-get install redis-server

# Configure for caching and Celery
# /etc/redis/redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lru
```

#### 1.3 Environment Configuration
Create `.env.production`:
```env
# Database
DATABASE_URL=postgresql://user:pass@localhost/iconextractor_prod

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1

# Storage Configuration
STORAGE_MODE=stateless
TEMP_DIR=/tmp/iconextractor
MAX_PROCESSING_TIME=300
ENABLE_RESULT_CACHE=true
CACHE_TTL=300

# Processing
ENABLE_AI_MODELS=true
MAX_WORKERS=4
```

### Phase 2: Code Migration

#### 2.1 Update API Endpoints
Modify endpoints to support stateless processing:

```python
# api/app/routers/extractions.py
@router.post("/process", response_class=StreamingResponse)
async def process_stateless(
    file: UploadFile = File(...),
    mode: ProcessingMode = Form(ProcessingMode.ICON),
    options: Dict = Form({})
):
    """Process file and stream results without storage"""
    
    async def generate():
        content = await file.read()
        
        with temporary_processing_directory() as temp_dir:
            # Process file
            results = await process_service.process(
                content, mode, options, temp_dir
            )
            
            # Create ZIP stream
            zip_buffer = create_zip_buffer(results)
            yield zip_buffer.getvalue()
    
    return StreamingResponse(
        generate(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename=results_{uuid4()}.zip"
        }
    )
```

#### 2.2 Implement Stateless Processing Service
```python
# api/app/services/processing.py
class StatelessProcessingService:
    def __init__(self):
        self.cache = Redis() if ENABLE_RESULT_CACHE else None
    
    async def process(self, file_data: bytes, mode: ProcessingMode, 
                     options: Dict, temp_dir: str) -> Dict[str, bytes]:
        # Check cache
        cache_key = self._generate_cache_key(file_data, mode, options)
        if self.cache and (cached := await self.cache.get(cache_key)):
            return pickle.loads(cached)
        
        # Process based on mode
        if mode == ProcessingMode.ICON:
            results = await self._extract_icons(file_data, temp_dir, options)
        elif mode == ProcessingMode.PORTRAIT:
            # Remove background first, then apply new background if specified
            removed = await self._remove_background(file_data, temp_dir, "portrait")
            results = await self._apply_background(removed, options.get('background'))
        elif mode == ProcessingMode.OBJECT:
            # Segment objects, then apply new background if specified
            segmented = await self._segment_objects(file_data, temp_dir, options)
            results = await self._apply_background(segmented, options.get('background'))
        
        # Cache results
        if self.cache:
            await self.cache.setex(
                cache_key, CACHE_TTL, pickle.dumps(results)
            )
        
        return results
    
    async def _apply_background(self, image_data: bytes, background_option: Dict) -> bytes:
        """Apply background to transparent image"""
        if not background_option or background_option.get('type') == 'transparent':
            return image_data
        
        # Load image with alpha channel
        image = Image.open(BytesIO(image_data)).convert('RGBA')
        
        if background_option['type'] == 'color':
            # Apply solid color background
            color = background_option.get('value', '#FFFFFF')
            bg = Image.new('RGBA', image.size, color)
            bg.paste(image, mask=image.split()[3])
            result = bg.convert('RGB')
            
        elif background_option['type'] == 'blur':
            # Blur original background
            blur_intensity = background_option.get('intensity', 10)
            # Implementation for blur effect
            result = apply_blur_background(image, blur_intensity)
            
        # Convert back to bytes
        buffer = BytesIO()
        result.save(buffer, format='PNG')
        return buffer.getvalue()
```

#### 2.3 Update Celery Tasks
```python
# api/app/worker/tasks.py
@celery.task(bind=True, max_retries=3)
def process_async(self, job_id: str, file_data: bytes, 
                  mode: str, options: dict):
    """Async processing without storage"""
    
    with temporary_processing_directory() as temp_dir:
        try:
            # Update job status
            update_job_status(job_id, "processing")
            
            # Process
            service = StatelessProcessingService()
            results = service.process(file_data, mode, options, temp_dir)
            
            # Store results temporarily in Redis
            redis_client.setex(
                f"results:{job_id}", 
                300,  # 5 minute TTL
                pickle.dumps(results)
            )
            
            # Update job status
            update_job_status(job_id, "completed")
            
            # Send webhook if configured
            if webhook_url := options.get('webhook_url'):
                send_webhook(webhook_url, job_id, "completed")
                
        except Exception as e:
            update_job_status(job_id, "failed", str(e))
            raise self.retry(exc=e)
```

### Phase 3: Feature Enablement

#### 3.1 Enable AI Models
```python
# api/app/core/ai_models.py
class AIModelManager:
    def __init__(self):
        if ENABLE_AI_MODELS:
            self.load_models()
    
    def load_models(self):
        # Load models into memory on startup
        self.rembg_model = new_session('u2net')  # General purpose
        self.portrait_model = new_session('u2netp')  # Optimized for people
        self.modnet_model = load_modnet_model()  # For portraits
        
    async def remove_background(self, image_data: bytes, mode: str) -> bytes:
        """Remove background based on mode"""
        if mode == 'portrait':
            # Use ModNet or U2NetP for better hair/edge handling
            return remove(image_data, session=self.portrait_model)
        else:
            # Use general model for objects
            return remove(image_data, session=self.rembg_model)
```

#### 3.2 Implement All Processing Modes

**ICON Mode** (existing):
- Grid detection and icon extraction
- Support for custom grid sizes
- Black background handling

**PORTRAIT Mode** (AI-based):
- Use ModNet or U²-Net for people-focused removal
- Optimize for human subjects
- Hair and edge refinement

**OBJECT Mode** (AI-based):
- Use SAM or rembg for general object segmentation
- Support multiple object detection
- Preserve object details

**Background Options** (all modes):
- Transparent (default)
- Solid colors: White, Blue, Red, Gray, Custom
- Blur original background
- ID photo presets

### Phase 4: Production Deployment

#### 4.1 Create Production Start Script
```bash
#!/bin/bash
# start-production.sh

# Load environment
export $(cat .env.production | xargs)

# Start Redis
redis-server --daemonize yes

# Start PostgreSQL
sudo service postgresql start

# Run migrations
alembic upgrade head

# Start Celery workers
celery -A api.app.worker worker --loglevel=info --concurrency=4 &

# Start Celery beat (for cleanup tasks)
celery -A api.app.worker beat --loglevel=info &

# Start API server
uvicorn api.app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### 4.2 Docker Deployment
```yaml
# docker-compose.production.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: iconextractor
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    command: redis-server --maxmemory 2gb --maxmemory-policy allkeys-lru

  api:
    build: 
      context: .
      dockerfile: Dockerfile.production
    environment:
      - STORAGE_MODE=stateless
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres/iconextractor
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    ports:
      - "8000:8000"
    tmpfs:
      - /tmp/iconextractor:size=2G

  worker:
    build: 
      context: .
      dockerfile: Dockerfile.production
    command: celery -A api.app.worker worker --loglevel=info
    environment:
      - STORAGE_MODE=stateless
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres/iconextractor
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    tmpfs:
      - /tmp/iconextractor:size=2G

volumes:
  postgres_data:
```

### Phase 5: Testing & Validation

#### 5.1 Test Stateless Processing
- Verify temporary files are cleaned up
- Test concurrent processing
- Validate memory usage under load
- Ensure all processing modes work

#### 5.2 Performance Testing
```bash
# Load test with Apache Bench
ab -n 1000 -c 10 -p test_image.png http://localhost:8000/api/v1/process

# Monitor memory usage
htop

# Check temp directory cleanup
watch -n 1 'ls -la /tmp/iconextractor*'
```

#### 5.3 Integration Tests
- Test streaming responses
- Verify caching behavior
- Test async job processing
- Validate webhook notifications

## Rollback Plan

If issues arise:
1. Keep lite version running on different port
2. Use nginx to gradually shift traffic
3. Monitor error rates and performance
4. Quick rollback: `./start-lite.sh`

## Preserving Existing Functionality

### Critical Features to Maintain

1. **API Compatibility**
   - Keep exact same endpoint paths and response formats
   - Preserve field names (camelCase) for frontend compatibility
   - Maintain WebSocket message formats
   - Support both metadata.json formats

2. **Processing Behavior**
   - Same file naming conventions (icon_r{row}_c{col}.png)
   - Identical progress stages and percentages
   - Preserve black background removal algorithm
   - Maintain all quality modes

3. **Feature Parity Checklist**
   - [ ] All 3 modes work identically
   - [ ] Grid detection unchanged
   - [ ] Background options preserved
   - [ ] File format support maintained
   - [ ] Error messages consistent

### Migration Strategy

1. **Parallel Testing**
   - Run lite and production versions side-by-side
   - Compare outputs pixel-by-pixel
   - Validate timing and performance
   - Ensure WebSocket behavior matches

2. **Gradual Rollout**
   - Use feature flags for new backend
   - A/B test with subset of users
   - Monitor for any discrepancies
   - Quick rollback capability

3. **Validation Process**
   - Use comprehensive validation checklist
   - Automated regression tests
   - Manual QA for edge cases
   - Performance benchmarking

## Timeline

- **Week 1**: Infrastructure setup and environment configuration
- **Week 2**: Code migration and stateless implementation
- **Week 3**: AI model integration and testing
- **Week 4**: Production deployment and monitoring setup

## Success Criteria

- [ ] All processing modes functional
- [ ] No persistent file storage
- [ ] Automatic cleanup working
- [ ] Response times < 5s for average images
- [ ] Memory usage stable under load
- [ ] Zero storage growth over time