# Style Gallery Backend Design Document

## Overview
This document outlines the complete backend implementation for the Style Gallery feature, which allows users to transform images into artistic styles using AI models via the Runware API.

## Architecture Overview

```
Frontend → API Router → Service Layer → Worker Tasks → Runware API
                ↓            ↓              ↓
            Database    Point System    Analytics
```

## 1. Database Schema

### 1.1 Styles Table
```sql
CREATE TABLE styles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(50) UNIQUE NOT NULL,  -- 'one-line', 'watercolor', 'oil-painting'
    name VARCHAR(100) NOT NULL,        -- 'One-Line Drawing'
    description TEXT,
    gradient VARCHAR(100),              -- 'from-purple-600 to-pink-600'
    icon VARCHAR(50),                   -- 'Brush', 'Palette', 'Sparkles'
    is_active BOOLEAN DEFAULT TRUE,
    display_order INTEGER DEFAULT 0,
    generation_cost INTEGER DEFAULT 2,
    hd_download_cost INTEGER DEFAULT 2,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 1.2 Style Templates Table
```sql
CREATE TABLE style_templates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    style_id UUID REFERENCES styles(id) NOT NULL,
    code VARCHAR(50) NOT NULL,         -- 'minimal', 'detailed'
    name VARCHAR(100) NOT NULL,
    description TEXT,
    preview_image_path VARCHAR(500),   -- Local: /static/styles/templates/...
    thumbnail_image_path VARCHAR(500),
    preview_image_url VARCHAR(1000),   -- API URL
    thumbnail_image_url VARCHAR(1000),
    default_model VARCHAR(100),
    default_prompt TEXT,
    default_parameters JSON,
    is_active BOOLEAN DEFAULT TRUE,
    display_order INTEGER DEFAULT 0,
    usage_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(style_id, code)
);
```

### 1.3 AI Models Table
```sql
CREATE TABLE ai_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(50) UNIQUE NOT NULL,  -- 'kontext_dev', 'kontext_pro'
    model_id VARCHAR(100) UNIQUE NOT NULL,  -- 'runware:106@1'
    name VARCHAR(100) NOT NULL,
    provider VARCHAR(50),
    task_type VARCHAR(50) DEFAULT 'imageInference',
    supports_styles JSON,               -- ['one-line', 'watercolor']
    default_parameters JSON,
    parameter_schema JSON,
    cost_per_generation FLOAT DEFAULT 0.0,
    max_resolution INTEGER DEFAULT 2048,
    is_active BOOLEAN DEFAULT TRUE,
    is_premium BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 1.4 Style Jobs Table
```sql
CREATE TABLE style_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    style_id UUID REFERENCES styles(id) NOT NULL,
    template_id UUID REFERENCES style_templates(id),
    model_id UUID REFERENCES ai_models(id),
    custom_prompt TEXT,
    final_prompt TEXT,
    model_parameters JSON,
    original_filename VARCHAR(255),
    original_file_key VARCHAR(500),    -- S3 key
    processed_file_key VARCHAR(500),   -- S3 key
    preview_file_key VARCHAR(500),     -- S3 key
    celery_task_id VARCHAR(200),
    processing_time_ms INTEGER,
    api_response JSON,
    api_cost FLOAT,
    points_charged INTEGER DEFAULT 2,
    hd_downloaded BOOLEAN DEFAULT FALSE,
    hd_download_points INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    INDEX idx_style_job_user_status (user_id, status),
    INDEX idx_style_job_created (created_at)
);
```

### 1.5 Style Analytics Table
```sql
CREATE TABLE style_analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) NOT NULL,
    style_id UUID REFERENCES styles(id) NOT NULL,
    template_id UUID REFERENCES style_templates(id),
    model_id UUID REFERENCES ai_models(id),
    generation_count INTEGER DEFAULT 0,
    hd_download_count INTEGER DEFAULT 0,
    total_points_spent INTEGER DEFAULT 0,
    total_processing_time_ms BIGINT DEFAULT 0,
    date DATE NOT NULL,
    hour INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, style_id, template_id, model_id, date, hour)
);
```

### 1.6 Update Extraction Mode Enum
```sql
ALTER TYPE extraction_mode ADD VALUE 'style_transformation';
```

## 2. Storage Strategy

### 2.1 Template Images (Local Storage)
```
/app/static/styles/templates/
  one-line/
    minimal/
      preview.jpg     # 800x600
      thumbnail.jpg   # 200x150
    detailed/
      preview.jpg
      thumbnail.jpg
  watercolor/
    soft-wash/
      preview.jpg
      thumbnail.jpg
  oil-painting/
    classic/
      preview.jpg
      thumbnail.jpg
```

### 2.2 User-Generated Images (S3)
```
s3://bucket/styles/user_generations/
  {user_id}/
    {job_id}/
      original_{filename}
      result.png
      result_watermarked.png
      preview.jpg
```

## 3. API Endpoints

### 3.1 Public Endpoints
- `GET /api/v1/styles/available` - List all styles and templates
- `GET /api/v1/styles/models` - List available AI models
- `POST /api/v1/styles/generate` - Generate style (requires auth)
- `GET /api/v1/styles/status/{job_id}` - Check job status
- `POST /api/v1/styles/download-hd/{job_id}` - Download HD result (requires auth)
- `GET /api/v1/styles/history` - User's generation history (requires auth)
- `GET /api/v1/styles/templates/{style}/{template}/{type}` - Serve template images

### 3.2 Admin Endpoints
- `POST /api/v1/admin/styles/templates/upload` - Upload template preview
- `DELETE /api/v1/admin/styles/templates/{style}/{template}/images` - Delete template images

## 4. Generation Request Parameters

### 4.1 POST /api/v1/styles/generate
```json
{
  "style_code": "one-line",        // Required: Style identifier
  "template_code": "minimal",      // Optional: Template identifier
  "model_code": "kontext_dev",     // Required: AI model to use
  "custom_prompt": "artistic ...",  // Required: User's custom prompt
  "model_parameters": {             // Optional: Model-specific params
    "steps": 35,
    "guidanceScale": 7.5
  }
}
```

## 5. Available Models

### 5.1 Model Configurations
```python
models = {
    "kontext_dev": {
        "model_id": "runware:106@1",
        "name": "FLUX.1 Kontext [dev]",
        "default_parameters": {
            "CFGScale": 5.0,
            "steps": 30,
            "scheduler": "DPM++2M",
            "outputQuality": 85,
            "outputFormat": "PNG"
        }
    },
    "kontext_pro": {
        "model_id": "bfl:3@1",
        "name": "FLUX.1 Kontext [pro]",
        "is_premium": true,
        "default_parameters": {
            "height": 1024,
            "width": 1024,
            "guidanceScale": 7.5,
            "steps": 40,
            "outputQuality": 95
        }
    },
    "flux_dev": {
        "model_id": "civitai:133005@348913",
        "name": "Flux Dev",
        "default_parameters": {
            "strength": 0.7,
            "guidanceScale": 6.0,
            "steps": 30
        }
    }
}
```

## 6. Worker Task Flow

### 6.1 Processing Pipeline
1. Update job status to PROCESSING
2. Load model configuration
3. Merge default and custom parameters
4. Apply style-specific adjustments
5. Call Runware API
6. Store result images in S3
7. Generate preview
8. Update job status
9. Track analytics

### 6.2 Style-Specific Parameter Adjustments
- **one-line**: Higher guidance scale (8.0+) for cleaner lines
- **watercolor**: Lower strength (0.6) for softer transformation
- **oil-painting**: More steps (45+) for texture detail

## 7. Points System Integration

### 7.1 Cost Structure
- Style Generation: 2 points
- HD Download: 2 additional points
- Total for full experience: 4 points

### 7.2 Point Deduction Flow
1. Check balance before generation
2. Deduct points on job creation
3. Additional deduction for HD download
4. Track in analytics

## 8. Analytics Tracking

### 8.1 Metrics Tracked
- Generation count by style/template/model
- HD download count
- Total points spent
- Processing time
- Popular combinations
- Hourly/daily aggregations

## 9. Environment Variables

```bash
# Runware API
RUNWARE_API_KEY=your_key_here

# Style Generation
STYLE_GENERATION_COST=2
STYLE_HD_DOWNLOAD_COST=2

# Storage
STATIC_DIR=/app/static
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
S3_BUCKET_NAME=your-bucket
S3_REGION=us-east-1

# Optional CDN
CDN_BASE_URL=https://cdn.example.com
```

## 10. Implementation Checklist

- [ ] Create database migrations
- [ ] Implement database models
- [ ] Create storage services (local + S3)
- [ ] Implement Runware integration
- [ ] Create API routers
- [ ] Implement service layer
- [ ] Create worker tasks
- [ ] Add analytics tracking
- [ ] Create admin endpoints
- [ ] Seed initial data
- [ ] Add unit tests
- [ ] Add integration tests
- [ ] Update API documentation
- [ ] Deploy and test

## 11. Security Considerations

- Template images: Public, cached, served locally
- User originals: Private S3, accessible only by owner
- Results: Private S3 with presigned URLs
- HD downloads: Track to prevent duplicate charges
- Rate limiting on generation endpoint
- Input validation for prompts and parameters

## 12. Performance Optimizations

- Template images served with CDN-friendly cache headers
- Preview generation for faster display
- Async processing with Celery
- Database indexes on frequently queried fields
- Connection pooling for Runware API
- Retry logic with exponential backoff

## 13. Error Handling

- Graceful Runware API failures
- Retry mechanism (3 attempts)
- Point refund on permanent failure
- Clear error messages to users
- Comprehensive logging
- Dead letter queue for failed jobs

## 14. Monitoring

- Job success/failure rates
- Average processing time
- API response times
- Point consumption patterns
- Model usage distribution
- Error frequency by type