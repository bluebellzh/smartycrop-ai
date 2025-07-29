# 🐳 Docker Deployment Guide - Enhanced Extraction Update

## Overview

This guide covers deploying the enhanced icon extraction system with improved quality using Docker.

## 📋 Prerequisites

- Docker and Docker Compose installed
- Access to the iconExtractor repository
- For production: `.env` file configured with production values

## 🚀 Quick Deployment

### Development Environment
```bash
# Deploy enhanced extraction
./deploy-enhanced-extraction.sh

# Verify deployment
./verify-enhanced-extraction.sh
```

### Production Environment
```bash
# Deploy to production
./deploy-enhanced-extraction.sh --production

# Verify deployment
./verify-enhanced-extraction.sh
```

## 📦 What Gets Updated

### 1. **Dependencies**
- `opencv-contrib-python>=4.8.0` added for guided filter support
- Already included in `requirements-ai-minimal.txt`

### 2. **Code Files**
- `api/pure_ai_icon_extractor_enhanced.py` - Enhanced extractor
- `api/worker/tasks/extraction.py` - Updated to use enhanced version

### 3. **Docker Images**
The deployment script rebuilds:
- API service image
- Worker service image (includes Celery workers)

## 🔧 Manual Deployment Steps

If you prefer manual deployment:

### 1. Stop Current Services
```bash
# Development
docker-compose stop api worker

# Production
docker-compose -f docker-compose.production.yml stop api celery_worker
```

### 2. Rebuild Images
```bash
# Development
docker-compose build --no-cache api

# Production
docker-compose -f docker-compose.production.yml build --no-cache api celery_worker
```

### 3. Start Updated Services
```bash
# Development
docker-compose up -d api worker

# Production
docker-compose -f docker-compose.production.yml up -d api celery_worker
```

### 4. Verify Deployment
```bash
# Check logs for enhanced extractor
docker-compose logs worker | grep -i enhanced

# For production
docker-compose -f docker-compose.production.yml logs celery_worker | grep -i enhanced
```

## 🧪 Testing the Enhancement

### 1. Create Test Image
```python
# Black background test image
import numpy as np
from PIL import Image

# Create 400x400 black image with white squares
img = np.zeros((400, 400, 3), dtype=np.uint8)
for i in range(4):
    for j in range(4):
        x, y = j * 100 + 25, i * 100 + 25
        img[y:y+50, x:x+50] = 255
        
Image.fromarray(img).save('test_black_bg.png')
```

### 2. Test via API
```bash
# Upload and extract
curl -X POST http://localhost:8000/api/v1/extractions \
  -H "X-API-Key: your-api-key" \
  -F "file=@test_black_bg.png" \
  -F "grid_rows=4" \
  -F "grid_cols=4"
```

### 3. Check Quality Metrics
Look for in the response:
- `ai_quality_score` > 0.8
- `edge_refinement_score` > 0.85
- `black_background_processed`: true

## 📊 Monitoring

### Check Worker Logs
```bash
# Development
docker-compose logs -f worker

# Production
docker-compose -f docker-compose.production.yml logs -f celery_worker
```

### Key Log Messages
- `"Initializing ENHANCED Pure AI Icon Extractor v4.0"`
- `"Black Background: Enhanced processing applied"`
- `"Enhanced grid detection result"`
- Quality scores and edge refinement metrics

### Performance Monitoring
```bash
# View Celery tasks
docker-compose exec flower celery -A worker.celery_app inspect active

# Check task timings
docker-compose logs worker | grep "processing_time"
```

## 🔄 Rollback Procedure

If you need to rollback:

### 1. Revert Code Changes
```bash
# Revert extraction.py
git checkout api/worker/tasks/extraction.py

# Remove enhanced extractor
rm api/pure_ai_icon_extractor_enhanced.py
```

### 2. Rebuild and Restart
```bash
# Development
docker-compose build --no-cache api
docker-compose up -d api worker

# Production
docker-compose -f docker-compose.production.yml build --no-cache api celery_worker
docker-compose -f docker-compose.production.yml up -d api celery_worker
```

## 🐛 Troubleshooting

### Issue: Enhanced extractor not found
```bash
# Check if file exists in container
docker-compose exec worker ls -la /app/pure_ai_icon_extractor_enhanced.py

# Solution: Rebuild image
docker-compose build --no-cache api
```

### Issue: OpenCV contrib missing
```bash
# Check in container
docker-compose exec worker python -c "import cv2; cv2.ximgproc.guidedFilter"

# Solution: Check requirements-ai-minimal.txt includes opencv-contrib-python
```

### Issue: Poor quality still observed
```bash
# Check worker is using ultra quality
docker-compose exec worker grep "ai_quality" /app/worker/tasks/extraction.py

# Should show: ai_quality="ultra"
```

## 📈 Expected Improvements

After deployment, you should see:

| Metric | Before | After |
|--------|--------|-------|
| Average Quality Score | 0.5-0.7 | 0.8-0.95 |
| Edge Quality | N/A | 0.85+ |
| Black BG Success Rate | ~60% | ~95% |
| Processing Time | 2-3s | 2.5-4s |

## 🎯 Best Practices

1. **Always verify deployment** using the verification script
2. **Monitor initial extractions** closely after deployment
3. **Keep original code** for quick rollback if needed
4. **Test with various images** including black backgrounds
5. **Check memory usage** - enhanced processing uses slightly more RAM

## 📝 Notes

- The enhanced extractor is backward compatible
- No API changes required
- Database schema remains unchanged
- Existing extractions are not affected
- New extractions will automatically use enhanced processing

## 🆘 Support

If you encounter issues:
1. Check worker logs for errors
2. Run verification script
3. Ensure all dependencies are installed
4. Verify Docker images were rebuilt

For persistent issues, check:
- `EXTRACTION_QUALITY_IMPROVEMENT.md` for technical details
- Worker logs for specific error messages
- Container resource limits (CPU/memory)