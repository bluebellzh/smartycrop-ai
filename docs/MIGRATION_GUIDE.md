# Icon Extractor Pro - Migration Guide

This guide covers the migration from the old 4-mode system to the new 3-mode architecture.

## Overview of Changes

### Processing Modes

**Old System (4 modes)**:
1. Icon Extraction
2. Background Removal  
3. Background Replacement
4. Object Segmentation

**New System (3 modes)**:
1. Icon Extraction
2. Portrait Removal
3. Object Segmentation

Background replacement is now a two-phase process instead of a separate mode.

## API Changes

### Mode Parameter

The `mode` parameter now accepts:
- `icon` - Extract icons from grids
- `portrait` - Remove backgrounds from portraits  
- `object` - Segment objects from images

The old `background_removal` and `background_replacement` modes are deprecated.

### Endpoint Changes

#### Main Extraction Endpoint

**Old**: 
```
POST /api/v1/extractions
Content-Type: application/json
```

**New**:
```
POST /api/v1/extractions
Content-Type: multipart/form-data
```

The endpoint now accepts multipart form data instead of JSON.

#### Background Operations

Background operations are now split into two phases:

**Phase 1 - Remove Background**:
```
POST /api/v1/extractions/remove-background
Content-Type: multipart/form-data

Parameters:
- file: Image file
- output_format: png|webp
- quality: 1-100
```

**Phase 2 - Apply Background**:
```
POST /api/v1/extractions/apply-background
Content-Type: application/json

{
  "job_id": "uuid-from-phase-1",
  "background": {
    "background_type": "COLOR",
    "color": "#FFFFFF"
  }
}
```

### Request Format Changes

#### Old Format (JSON):
```json
{
  "image_url": "https://example.com/image.jpg",
  "mode": "background_removal",
  "grid_spec": {
    "rows": 4,
    "cols": 4
  }
}
```

#### New Format (Multipart):
```bash
curl -X POST http://localhost/api/v1/extractions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@image.jpg" \
  -F "mode=portrait" \
  -F "grid_rows=4" \
  -F "grid_cols=4"
```

### Response Format Changes

The response structure remains similar, but some fields have changed:

#### Status Field
- Old: `JobStatusEnum.COMPLETED`
- New: `JobStatus.COMPLETED`

#### Processing Step Field
- Old: `ProcessingStepEnum.SINGLE`
- New: `ProcessingStep.SINGLE`

## Frontend Changes

### Mode Selection

Update your mode selection to use only 3 modes:

```javascript
// Old
const modes = ['icon', 'background_removal', 'background_replacement', 'object'];

// New
const modes = ['icon', 'portrait', 'object'];
```

### Environment Variables

Add to your frontend `.env`:
```
VITE_MODE_COUNT=3
VITE_DISABLE_WEBSOCKET=true  # For production
```

### API Client Updates

Update your API client to use multipart form data:

```javascript
// Old
const response = await fetch('/api/v1/extractions', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${apiKey}`
  },
  body: JSON.stringify({
    image_url: imageUrl,
    mode: 'background_removal'
  })
});

// New
const formData = new FormData();
formData.append('file', imageFile);
formData.append('mode', 'portrait');

const response = await fetch('/api/v1/extractions', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${apiKey}`
  },
  body: formData
});
```

## Database Migration

### Enum Updates

Run the following migrations to update database enums:

```sql
-- Update job status enum
ALTER TYPE jobstatusenum RENAME TO jobstatus;

-- Update processing step enum  
ALTER TYPE processingstep RENAME VALUE 'REMOVE' TO 'REMOVE';
ALTER TYPE processingstep RENAME VALUE 'APPLY' TO 'APPLY';
ALTER TYPE processingstep RENAME VALUE 'SINGLE' TO 'SINGLE';
```

Or use Alembic:
```bash
alembic upgrade head
```

### Data Migration

For existing jobs with old modes:
```sql
-- Map old modes to new modes
UPDATE extraction_jobs 
SET user_metadata = jsonb_set(
  user_metadata, 
  '{mode}', 
  CASE 
    WHEN user_metadata->>'mode' = 'background_removal' THEN '"portrait"'
    WHEN user_metadata->>'mode' = 'background_replacement' THEN '"portrait"'
    ELSE user_metadata->'mode'
  END
)
WHERE user_metadata->>'mode' IN ('background_removal', 'background_replacement');
```

## Backend Code Updates

### Import Updates

Update all imports from old enum names:

```python
# Old
from app.models.database import JobStatusEnum, ProcessingStepEnum

# New  
from app.models.database import JobStatus, ProcessingStep
```

### Status Comparisons

Update status comparisons to use `.value`:

```python
# Old
if job.status == JobStatusEnum.COMPLETED:
    pass

# New
if job.status == JobStatus.COMPLETED:
    pass

# Or when setting values
job.status = JobStatus.COMPLETED  # SQLAlchemy model
status = JobStatus.COMPLETED.value  # String value
```

### Storage Service

Update storage service initialization:

```python
# Old
storage_service = StorageService()

# New
from app.services.storage import get_storage_service
storage_service = get_storage_service()
```

## Docker & Deployment Updates

### Environment Variables

Update your `.env.production`:
```bash
# Frontend
VITE_MODE_COUNT=3
VITE_DISABLE_WEBSOCKET=true

# Backend
STORAGE_BACKEND=local
API_KEY=your-api-key
```

### Docker Compose

Ensure all services are using the latest configuration:
```bash
docker-compose -f docker-compose.production.yml down
docker-compose -f docker-compose.production.yml up -d
```

## Testing the Migration

### 1. Test API Authentication
```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
  http://localhost/api/v1/extractions
```

### 2. Test Each Mode
```bash
# Icon extraction
curl -X POST http://localhost/api/v1/extractions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@icons.jpg" \
  -F "mode=icon" \
  -F "grid_rows=4" \
  -F "grid_cols=4"

# Portrait removal
curl -X POST http://localhost/api/v1/extractions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@portrait.jpg" \
  -F "mode=portrait"

# Object segmentation
curl -X POST http://localhost/api/v1/extractions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@object.jpg" \
  -F "mode=object"
```

### 3. Test Background Operations
```bash
# Phase 1: Remove background
curl -X POST http://localhost/api/v1/extractions/remove-background \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@portrait.jpg"

# Phase 2: Apply background
curl -X POST http://localhost/api/v1/extractions/apply-background \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "JOB_ID_FROM_PHASE_1",
    "background": {
      "background_type": "COLOR",
      "color": "#FF0000"
    }
  }'
```

## Common Issues & Solutions

### 1. 403 Forbidden Errors
- Ensure API key is added to database
- Check Authorization header format

### 2. Enum Import Errors
- Update all imports to use new names
- Remove `Enum` suffix from imports

### 3. WebSocket Errors
- Set `VITE_DISABLE_WEBSOCKET=true` in production
- WebSocket is optional and can be disabled

### 4. Job Status Comparison Errors
- Use `.value` when comparing with strings
- Update worker tasks to use enum values correctly

### 5. Storage Service Errors
- Use `get_storage_service()` instead of direct instantiation
- Ensure `STORAGE_BACKEND=local` is set

## Rollback Plan

If you need to rollback:

1. **Database**: Restore from backup
2. **Code**: Revert to previous git commit
3. **Docker**: Use previous image tags
4. **Environment**: Restore old `.env` files

## Support

For migration assistance:
1. Check logs: `docker-compose logs -f`
2. Review this guide for common issues
3. Create GitHub issue with error details