# Icon Extractor API Documentation

## Overview

The Icon Extractor API provides a RESTful interface for extracting individual icons from grid-based image layouts. The API supports both synchronous and asynchronous processing, multiple export formats, and batch operations.

**Base URL**: `https://api.iconextractor.com`  
**API Version**: `v1`  
**Current Version**: `1.0.0`

## Authentication

All API requests require authentication using an API key. Include your API key in the request headers:

```http
Authorization: Bearer YOUR_API_KEY
```

### Obtaining an API Key

API keys are issued through the admin portal or by contacting support. Each key is associated with:
- Rate limits
- Usage quotas
- Allowed operations
- Webhook endpoints

### Example Request

```bash
curl -X GET https://api.iconextractor.com/api/v1/health \
  -H "Authorization: Bearer your-api-key-here"
```

## Rate Limiting

API requests are rate limited to ensure fair usage and system stability.

### Default Limits

| Tier | Requests/Minute | Burst | Concurrent Jobs | Max File Size |
|------|----------------|-------|-----------------|---------------|
| Free | 10 | 5 | 3 | 10MB |
| Basic | 60 | 20 | 10 | 25MB |
| Pro | 300 | 50 | 50 | 50MB |
| Enterprise | Custom | Custom | Unlimited | 100MB |

### Rate Limit Headers

All responses include rate limit information:

```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1672531200
X-RateLimit-Burst-Limit: 20
X-RateLimit-Burst-Remaining: 15
```

### Rate Limit Exceeded Response

```json
{
  "error": "Rate limit exceeded",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "detail": "You have exceeded the rate limit. Please retry after 1672531200",
  "retry_after": 1672531200
}
```

## Processing Modes

The API supports three distinct processing modes:

### Icon Mode (default)
Extracts individual icons from a grid layout. Requires grid specification.
- Model: Standard U2Net for background removal
- Output: Multiple icon files based on grid

### Portrait Mode
Optimized for human portraits with specialized background removal.
- Model: U2Net Human Segmentation (`u2net_human_seg`)
- Output: Single image with transparent background
- Grid parameters ignored

### Object Mode
General object segmentation for non-human subjects.
- Model: Standard U2Net
- Output: Single image with transparent background
- Grid parameters ignored

## RESTful Endpoints

### Health Check

#### Check API Health

```http
GET /api/v1/health
```

**Response**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "services": {
    "database": "connected",
    "redis": "connected",
    "storage": "connected",
    "worker": "healthy"
  }
}
```

### Icon Extraction

#### Submit Extraction Job

```http
POST /api/v1/extractions
```

**Request Body**
```json
{
  "image_url": "https://example.com/icon-grid.png",
  "mode": "icon",
  "grid": {
    "rows": 4,
    "cols": 4
  },
  "export_formats": ["png", "svg", "sprite_sheet"],
  "webhook_url": "https://your-app.com/webhook",
  "metadata": {
    "project_id": "12345",
    "source": "mobile_app"
  }
}
```

**Parameters**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `image_url` | string | Yes* | URL of the image to process |
| `mode` | string | No | Processing mode: `icon` (default), `portrait`, or `object` |
| `grid` | object | No | Manual grid specification (only for `icon` mode) |
| `grid.rows` | integer | No | Number of rows (1-20, only for `icon` mode) |
| `grid.cols` | integer | No | Number of columns (1-20, only for `icon` mode) |
| `export_formats` | array | No | Desired formats: `png`, `svg`, `sprite_sheet`, `zip` |
| `webhook_url` | string | No | URL for completion notification |
| `metadata` | object | No | Custom metadata (max 1KB) |

*Required if not using file upload

**Response**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "estimated_completion": "2024-01-15T10:32:00Z",
  "progress": 0
}
```

#### Submit with File Upload

```http
POST /api/v1/extractions/upload
Content-Type: multipart/form-data
```

**Form Data**
- `file`: Image file (required)
- `mode`: Processing mode - `icon`, `portrait`, or `object` (optional, default: `icon`)
- `grid_rows`: Number of rows (optional, used only for `icon` mode)
- `grid_cols`: Number of columns (optional, used only for `icon` mode)
- `export_formats`: Comma-separated formats (optional)
- `webhook_url`: Webhook URL (optional)

**Example**
```bash
curl -X POST https://api.iconextractor.com/api/v1/extractions/upload \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@icons.png" \
  -F "grid_rows=4" \
  -F "grid_cols=4" \
  -F "export_formats=png,svg"
```

#### Get Job Status

```http
GET /api/v1/extractions/{job_id}
```

**Response**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "progress": 45.5,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:31:00Z",
  "estimated_completion": "2024-01-15T10:32:00Z",
  "result_url": null,
  "error": null
}
```

**Status Values**
- `pending`: Job queued for processing
- `processing`: Job currently being processed
- `completed`: Job successfully completed
- `failed`: Job failed with error
- `cancelled`: Job was cancelled

#### Get Extraction Results

```http
GET /api/v1/extractions/{job_id}/results
```

**Response**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "created_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:32:00Z",
  "processing_time_ms": 2000,
  "source_image": {
    "url": "https://storage.iconextractor.com/source/550e8400.png",
    "width": 1024,
    "height": 1024,
    "format": "png",
    "size_bytes": 524288
  },
  "grid_info": {
    "detected": true,
    "rows": 4,
    "cols": 4,
    "cell_width": 256,
    "cell_height": 256,
    "confidence": 0.98
  },
  "background_info": {
    "detected": true,
    "color": "#FFFFFF",
    "transparency": true
  },
  "icons_extracted": 16,
  "icons": [
    {
      "name": "icon_001",
      "size": [256, 256],
      "grid_position": [0, 0],
      "download_url": "https://storage.iconextractor.com/icons/550e8400/icon_001.png"
    },
    {
      "name": "icon_002",
      "size": [256, 256],
      "grid_position": [0, 1],
      "download_url": "https://storage.iconextractor.com/icons/550e8400/icon_002.png"
    }
  ],
  "export_urls": {
    "png": "https://storage.iconextractor.com/exports/550e8400/icons_png.zip",
    "svg": "https://storage.iconextractor.com/exports/550e8400/icons_svg.zip",
    "sprite_sheet": "https://storage.iconextractor.com/exports/550e8400/sprite_sheet.png",
    "zip": "https://storage.iconextractor.com/exports/550e8400/all_formats.zip"
  }
}
```

#### Download Results

```http
GET /api/v1/extractions/{job_id}/download/{format}
```

**Formats**
- `png`: ZIP file containing all PNG icons
- `svg`: ZIP file containing all SVG icons
- `sprite_sheet`: Single PNG sprite sheet
- `zip`: ZIP containing all formats

**Response**
Binary stream with appropriate content type

**Headers**
```http
Content-Type: application/zip
Content-Disposition: attachment; filename="icons_550e8400_png.zip"
```

#### Cancel Job

```http
DELETE /api/v1/extractions/{job_id}
```

**Response**
```json
{
  "message": "Job cancelled successfully"
}
```

### Batch Processing

#### Submit Batch Job

```http
POST /api/v1/batch
```

**Request Body**
```json
{
  "jobs": [
    {
      "image_url": "https://example.com/icons1.png",
      "grid": {"rows": 4, "cols": 4},
      "export_formats": ["png"]
    },
    {
      "image_url": "https://example.com/icons2.png",
      "export_formats": ["svg", "png"]
    }
  ],
  "webhook_url": "https://your-app.com/batch-webhook"
}
```

**Response**
```json
{
  "batch_id": "batch_550e8400-e29b-41d4-a716-446655440000",
  "total_jobs": 2,
  "status": "processing",
  "created_at": "2024-01-15T10:30:00Z",
  "jobs": [
    {
      "job_id": "job1_id",
      "status": "pending"
    },
    {
      "job_id": "job2_id",
      "status": "pending"
    }
  ]
}
```

#### Get Batch Status

```http
GET /api/v1/batch/{batch_id}
```

**Response**
```json
{
  "batch_id": "batch_550e8400-e29b-41d4-a716-446655440000",
  "total_jobs": 2,
  "completed_jobs": 1,
  "failed_jobs": 0,
  "status": "processing",
  "jobs": [
    {
      "job_id": "job1_id",
      "status": "completed",
      "progress": 100,
      "result_url": "/api/v1/extractions/job1_id/results"
    },
    {
      "job_id": "job2_id",
      "status": "processing",
      "progress": 60,
      "result_url": null
    }
  ]
}
```

### Storage Operations

#### Get Upload URL

```http
POST /api/v1/storage/upload-url
```

**Request Body**
```json
{
  "filename": "icon-grid.png",
  "content_type": "image/png",
  "expires_in": 3600
}
```

**Response**
```json
{
  "upload_url": "https://storage.iconextractor.com/uploads/temp_123456?signature=...",
  "file_key": "uploads/550e8400/icon-grid.png",
  "expires_at": "2024-01-15T11:30:00Z"
}
```

**Usage**
```bash
# 1. Get presigned URL
UPLOAD_URL=$(curl -X POST ... | jq -r '.upload_url')

# 2. Upload file directly to storage
curl -X PUT "$UPLOAD_URL" \
  -H "Content-Type: image/png" \
  --data-binary @icon-grid.png

# 3. Use file_key in extraction request
```

## WebSocket Events

Connect to receive real-time updates for your extraction jobs.

### Connection

```javascript
const ws = new WebSocket('wss://api.iconextractor.com/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'auth',
    api_key: 'YOUR_API_KEY'
  }));
};
```

### Subscribe to Job Updates

```javascript
ws.send(JSON.stringify({
  type: 'subscribe',
  job_id: '550e8400-e29b-41d4-a716-446655440000'
}));
```

### Event Types

#### Progress Update
```json
{
  "type": "progress",
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "progress": 75.5,
  "status": "processing",
  "message": "Extracting icons..."
}
```

#### Status Change
```json
{
  "type": "status_change",
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "old_status": "processing",
  "new_status": "completed",
  "timestamp": "2024-01-15T10:32:00Z"
}
```

#### Job Complete
```json
{
  "type": "job_complete",
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "result_url": "/api/v1/extractions/550e8400/results",
  "icons_extracted": 16
}
```

#### Error
```json
{
  "type": "error",
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "error": "Failed to process image",
  "error_code": "PROCESSING_ERROR",
  "detail": "Invalid image format"
}
```

## Webhooks

Webhooks provide HTTP callbacks when jobs complete.

### Webhook Payload

```json
{
  "event": "job.completed",
  "timestamp": "2024-01-15T10:32:00Z",
  "job": {
    "job_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "completed",
    "created_at": "2024-01-15T10:30:00Z",
    "completed_at": "2024-01-15T10:32:00Z",
    "icons_extracted": 16,
    "result_url": "https://api.iconextractor.com/api/v1/extractions/550e8400/results"
  }
}
```

### Webhook Security

All webhooks include a signature header for verification:

```http
X-Webhook-Signature: sha256=abc123...
```

**Verification Example (Python)**
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(
        f"sha256={expected}",
        signature
    )
```

### Webhook Events

| Event | Description |
|-------|-------------|
| `job.completed` | Extraction job completed successfully |
| `job.failed` | Extraction job failed |
| `batch.completed` | All jobs in batch completed |
| `batch.partial` | Some jobs in batch failed |

### Retry Policy

Failed webhook deliveries are retried with exponential backoff:
- Attempt 1: Immediate
- Attempt 2: After 1 minute
- Attempt 3: After 5 minutes
- Attempt 4: After 15 minutes
- Attempt 5: After 1 hour

## Error Responses

All errors follow a consistent format:

```json
{
  "error": "Human readable error message",
  "error_code": "MACHINE_READABLE_CODE",
  "detail": "Additional context about the error",
  "request_id": "req_550e8400-e29b-41d4",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `UNAUTHORIZED` | 401 | Invalid or missing API key |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INVALID_IMAGE` | 400 | Image validation failed |
| `INVALID_GRID` | 400 | Grid specification invalid |
| `FILE_TOO_LARGE` | 400 | File exceeds size limit |
| `UNSUPPORTED_FORMAT` | 400 | Image format not supported |
| `PROCESSING_ERROR` | 500 | Internal processing error |
| `STORAGE_ERROR` | 500 | Storage operation failed |
| `WEBHOOK_DELIVERY_FAILED` | 500 | Webhook delivery failed |

### Error Response Examples

#### Invalid Image URL
```json
{
  "error": "Failed to download image from URL",
  "error_code": "INVALID_IMAGE",
  "detail": "The image URL returned a 404 status code",
  "request_id": "req_550e8400-e29b-41d4",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Unsupported Format
```json
{
  "error": "Unsupported image format",
  "error_code": "UNSUPPORTED_FORMAT",
  "detail": "Image format 'bmp' is not supported. Supported formats: png, jpg, jpeg, gif, webp",
  "request_id": "req_550e8400-e29b-41d4",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## SDK Examples

### Python

```python
import iconextractor

client = iconextractor.Client(api_key="YOUR_API_KEY")

# Submit extraction job
job = client.extract_icons(
    image_url="https://example.com/icons.png",
    grid={"rows": 4, "cols": 4},
    export_formats=["png", "svg"]
)

# Wait for completion
result = job.wait_for_completion(timeout=300)

# Download results
with open("icons.zip", "wb") as f:
    f.write(job.download("zip"))
```

### JavaScript/TypeScript

```typescript
import { IconExtractor } from '@iconextractor/sdk';

const client = new IconExtractor({ apiKey: 'YOUR_API_KEY' });

// Submit extraction job
const job = await client.extractIcons({
  imageUrl: 'https://example.com/icons.png',
  grid: { rows: 4, cols: 4 },
  exportFormats: ['png', 'svg']
});

// Poll for completion
const result = await job.waitForCompletion({ 
  pollInterval: 1000,
  timeout: 300000 
});

// Download results
const zipBuffer = await job.download('zip');
```

### cURL

```bash
# Submit job
JOB_ID=$(curl -X POST https://api.iconextractor.com/api/v1/extractions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://example.com/icons.png",
    "grid": {"rows": 4, "cols": 4},
    "export_formats": ["png", "svg"]
  }' | jq -r '.job_id')

# Check status
curl -X GET "https://api.iconextractor.com/api/v1/extractions/$JOB_ID" \
  -H "Authorization: Bearer YOUR_API_KEY"

# Download results
curl -X GET "https://api.iconextractor.com/api/v1/extractions/$JOB_ID/download/zip" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -o icons.zip
```

## Best Practices

### Image Guidelines

1. **Format**: Use PNG or JPEG for best results
2. **Resolution**: Minimum 512x512, maximum 8192x8192
3. **Grid Layout**: Clear borders between icons
4. **Background**: Consistent background color
5. **File Size**: Keep under 50MB

### API Usage

1. **Polling**: Use exponential backoff when polling status
2. **Webhooks**: Prefer webhooks over polling for production
3. **Batch Jobs**: Group related extractions in batches
4. **Error Handling**: Implement retry logic with backoff
5. **Caching**: Cache results to avoid duplicate processing

### Performance Tips

1. **Presigned URLs**: Use direct uploads for large files
2. **Grid Hints**: Provide grid dimensions when known
3. **Format Selection**: Only request needed formats
4. **Compression**: Enable gzip for API responses
5. **Connection Pooling**: Reuse HTTP connections

## Changelog

### Version 1.0.0 (2024-01-15)
- Initial release
- Basic icon extraction
- PNG and SVG export
- Batch processing
- Webhook support

### Upcoming Features
- AI-powered grid detection
- PDF support
- Real-time processing via WebSocket
- Custom icon naming
- Background pattern removal