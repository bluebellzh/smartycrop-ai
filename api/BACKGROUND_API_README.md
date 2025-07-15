# Background Replacement API

This document describes the new two-phase background replacement API endpoints.

## Overview

The background replacement feature now supports a two-step process:
1. **Remove Background**: Remove the background from an image, returning a transparent PNG
2. **Apply Background**: Apply a new background (color, gradient, pattern, or image) to the processed image

This approach allows users to see the background removal result before choosing a new background, and enables applying multiple different backgrounds without reprocessing the original image.

## Endpoints

### 1. Remove Background

Remove the background from an image.

**Endpoint**: `POST /api/v1/extractions/remove-background`

**Request Body**:
```json
{
  "image_url": "https://example.com/image.jpg",  // OR use image_key
  "image_key": "uploads/abc123.jpg",              // For uploaded images
  "output_format": "png",                         // Must support transparency (png or webp)
  "quality": 95,                                  // 1-100
  "webhook_url": "https://example.com/webhook",  // Optional
  "metadata": {                                   // Optional custom metadata
    "user_id": "12345"
  }
}
```

**Response**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2025-07-15T10:30:00Z",
  "estimated_completion": "2025-07-15T10:30:30Z"
}
```

### 2. Apply Background

Apply a background to an image that has already had its background removed.

**Endpoint**: `POST /api/v1/extractions/apply-background`

**Request Body**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",  // Parent job ID from removal step
  "background": {
    "background_type": "color",                       // color|gradient|pattern|image
    // For color background:
    "color": "#FF5733",
    // For gradient background:
    "gradient": {
      "start_color": "#FF5733",
      "end_color": "#3498DB",
      "direction": "vertical"                         // vertical|horizontal|diagonal
    },
    // For pattern background:
    "pattern": {
      "pattern_type": "stripes",                      // stripes|dots|grid
      "primary_color": "#FFFFFF",
      "secondary_color": "#CCCCCC",
      "scale": 1.0                                    // 0.1-10.0
    },
    // For image background:
    "image_url": "https://example.com/background.jpg",
    "image_key": "backgrounds/xyz789.jpg",
    "blur_radius": 5                                  // 0-100, optional
  },
  "output_format": "png",                             // png|jpeg|webp
  "quality": 95,
  "webhook_url": "https://example.com/webhook",
  "metadata": {}
}
```

**Response**:
```json
{
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "parent_job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2025-07-15T10:31:00Z",
  "estimated_completion": "2025-07-15T10:31:15Z"
}
```

### 3. Check Job Status

Check the status of any job (works for both removal and apply jobs).

**Endpoint**: `GET /api/v1/extractions/{job_id}`

**Response**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "progress": 100.0,
  "created_at": "2025-07-15T10:30:00Z",
  "updated_at": "2025-07-15T10:30:25Z",
  "estimated_completion": null,
  "result_url": "/api/v1/extractions/550e8400-e29b-41d4-a716-446655440000/results",
  "intermediate_result_url": "https://storage.example.com/preview.png",  // For removal jobs
  "error": null
}
```

## Background Types

### 1. Solid Color
```json
{
  "background_type": "color",
  "color": "#FF5733"  // Hex color code
}
```

### 2. Gradient
```json
{
  "background_type": "gradient",
  "gradient": {
    "start_color": "#FF5733",
    "end_color": "#3498DB",
    "direction": "vertical"  // vertical, horizontal, diagonal
  }
}
```

### 3. Pattern
```json
{
  "background_type": "pattern",
  "pattern": {
    "pattern_type": "stripes",  // stripes, dots, grid
    "primary_color": "#FFFFFF",
    "secondary_color": "#CCCCCC",
    "scale": 1.5  // Pattern size multiplier
  }
}
```

### 4. Image
```json
{
  "background_type": "image",
  "image_url": "https://example.com/background.jpg",  // OR use image_key
  "image_key": "backgrounds/custom.jpg",
  "blur_radius": 10  // Optional blur effect (0-100)
}
```

## Backward Compatibility

The existing `/api/v1/extractions/` endpoint still works for single-step processing. To use the new two-step flow:

1. Use the new endpoints (`/remove-background` and `/apply-background`)
2. OR set `processing_step: "remove"` in the existing endpoint

## Error Handling

All endpoints return standard error responses:

```json
{
  "error": "Invalid image format",
  "error_code": "INVALID_IMAGE",
  "detail": "Image must be PNG, JPEG, GIF, or WebP",
  "request_id": "req_123456",
  "timestamp": "2025-07-15T10:30:00Z"
}
```

Common error codes:
- `INVALID_IMAGE`: Invalid image format or corrupted file
- `JOB_NOT_FOUND`: Job ID not found or doesn't belong to your API key
- `PROCESSING_ERROR`: Error during image processing
- `STORAGE_ERROR`: Error uploading/downloading files

## Webhooks

Both endpoints support webhooks for job completion notifications:

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "intermediate_result_url": "https://storage.example.com/preview.png",  // For removal
  "result_url": "https://storage.example.com/final.png"                   // For apply
}
```

## Rate Limits

- Background removal: 100 requests per minute
- Background apply: 500 requests per minute (since it's faster)
- Status checks: 1000 requests per minute

## Best Practices

1. **Cache intermediate results**: The background-removed image is stored and can be reused multiple times
2. **Use appropriate formats**: 
   - PNG for images that need transparency
   - JPEG for photos without transparency (smaller file size)
   - WebP for modern web applications (best compression)
3. **Preview before final**: Check the intermediate result before applying backgrounds
4. **Batch processing**: Process multiple backgrounds for the same image by calling apply-background multiple times

## Example Workflow

```python
# Step 1: Remove background
response = requests.post("/api/v1/extractions/remove-background", json={
    "image_url": "https://example.com/product.jpg",
    "output_format": "png"
})
removal_job_id = response.json()["job_id"]

# Step 2: Wait for completion and check result
while True:
    status = requests.get(f"/api/v1/extractions/{removal_job_id}")
    if status.json()["status"] == "completed":
        preview_url = status.json()["intermediate_result_url"]
        break
    time.sleep(2)

# Step 3: Apply different backgrounds
# White background
white_bg = requests.post("/api/v1/extractions/apply-background", json={
    "job_id": removal_job_id,
    "background": {"background_type": "color", "color": "#FFFFFF"},
    "output_format": "jpeg"
})

# Gradient background
gradient_bg = requests.post("/api/v1/extractions/apply-background", json={
    "job_id": removal_job_id,
    "background": {
        "background_type": "gradient",
        "gradient": {
            "start_color": "#FF5733",
            "end_color": "#3498DB",
            "direction": "diagonal"
        }
    }
})
```