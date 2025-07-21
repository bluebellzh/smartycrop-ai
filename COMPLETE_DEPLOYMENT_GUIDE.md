# Complete Production Deployment Guide

## 🚀 Current Deployment Status

Your Icon Extractor application is now deployed with the following components:

### ✅ **Working Services**
- **PostgreSQL Database** (postgres:15-alpine) - ✅ Running
- **Redis Cache** (redis:7-alpine) - ✅ Running
- **API Server** (FastAPI) - ✅ Running
- **Frontend** (React + Nginx) - ✅ Running
- **Nginx Reverse Proxy** - ✅ Running
- **Cleanup Service** - ✅ Running

### ⚠️ **Services with Issues**
- **Celery Workers** - ❌ Import error (missing psycopg2-binary)
- **Celery Beat** - ❌ Same import error
- **Flower Monitoring** - ⚠️ May not work without Celery

## 🌐 How to Access Your Application

### **Main Application URLs**

1. **Frontend Web Application**
   - URL: http://localhost/
   - Description: The main React application for icon extraction
   - Features: Upload images, extract icons, apply backgrounds

2. **API Documentation (Swagger UI)**
   - URL: http://localhost/api/docs
   - Description: Interactive API documentation
   - Features: Test API endpoints directly from browser

3. **API ReDoc**
   - URL: http://localhost/api/redoc
   - Description: Alternative API documentation format

4. **API Health Check**
   - URL: http://localhost/api/v1/health
   - Description: Check system health status

5. **Flower (Celery Monitoring)**
   - URL: http://localhost:5555
   - Credentials: admin/admin
   - Note: Currently may not show workers due to import error

## 🔧 Fixing Remaining Issues

### **Fix Celery Workers (psycopg2 issue)**

The Celery workers are failing because `psycopg2-binary` was added to requirements.txt but the image needs to be rebuilt:

```bash
# 1. Rebuild all images with the fix
docker-compose -f docker-compose.production.yml build --no-cache

# 2. Restart all services
docker-compose -f docker-compose.production.yml down
docker-compose -f docker-compose.production.yml up -d

# 3. Check if Celery workers are running
docker-compose -f docker-compose.production.yml ps
docker logs iconextractor-celery_worker-1
```

## 📋 Complete Service Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Browser                               │
│                            ↓                                      │
│                    http://localhost/                              │
└─────────────────────────────────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Nginx Reverse Proxy                            │
│                    (Port 80/443)                                  │
│                                                                   │
│  Routes:                                                          │
│  - / → Frontend (React)                                           │
│  - /api/* → API Backend                                           │
│  - /ws → WebSocket                                                │
└─────────────────────────────────────────────────────────────────┘
         ↓                    ↓                    ↓
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│    Frontend     │ │   API Server    │ │   WebSocket     │
│  (React+Nginx)  │ │   (FastAPI)     │ │   (FastAPI)     │
│   Port: 80      │ │   Port: 8000    │ │   Port: 8000    │
└─────────────────┘ └─────────────────┘ └─────────────────┘
                             ↓
                    ┌─────────────────┐
                    │  Celery Workers │
                    │  (Background)    │
                    └─────────────────┘
                             ↓
         ┌───────────────────┴───────────────────┐
         ↓                                       ↓
┌─────────────────┐                     ┌─────────────────┐
│   PostgreSQL    │                     │     Redis       │
│   (Metadata)    │                     │  (Cache/Queue)  │
│   Port: 5432    │                     │   Port: 6379    │
└─────────────────┘                     └─────────────────┘
```

## 🎯 Using the Application

### **1. Via Web Interface**

1. Open http://localhost/ in your browser
2. You'll see the Icon Extractor interface
3. Upload an image to extract icons
4. Configure extraction settings
5. Download results

### **2. Via API**

```bash
# Health check
curl http://localhost/api/v1/health

# Upload and extract icons
curl -X POST http://localhost/api/v1/extractions/ \
  -F "file=@your_image.png" \
  -F "mode=icon" \
  -F "grid_rows=2" \
  -F "grid_cols=2"

# Check job status
curl http://localhost/api/v1/extractions/{job_id}

# Download results
curl http://localhost/api/v1/extractions/{job_id}/download -o results.zip
```

### **3. Background Removal (When Celery is Fixed)**

```bash
# Remove background
curl -X POST http://localhost/api/v1/extractions/remove-background \
  -F "file=@portrait.jpeg"

# Apply new background
curl -X POST http://localhost/api/v1/extractions/apply-background \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "your_job_id",
    "background_config": {
      "background_type": "COLOR",
      "color": "#FF0000"
    }
  }'
```

## 🛠️ Management Commands

### **Check Service Status**
```bash
# View all services
docker-compose -f docker-compose.production.yml ps

# View logs
docker-compose -f docker-compose.production.yml logs -f

# View specific service logs
docker logs iconextractor_api -f
docker logs iconextractor_frontend -f
docker logs iconextractor_nginx -f
```

### **Restart Services**
```bash
# Restart all
docker-compose -f docker-compose.production.yml restart

# Restart specific service
docker-compose -f docker-compose.production.yml restart api
docker-compose -f docker-compose.production.yml restart frontend
```

### **Stop Everything**
```bash
docker-compose -f docker-compose.production.yml down
```

### **Database Access**
```bash
# Connect to PostgreSQL
docker-compose -f docker-compose.production.yml exec postgres psql -U postgres -d iconextractor

# View extraction jobs
SELECT id, status, created_at FROM extraction_jobs ORDER BY created_at DESC LIMIT 10;
```

## 📊 Monitoring

### **Service Health**
- API Health: http://localhost/api/v1/health
- Frontend: http://localhost/ (should show React app)
- Flower: http://localhost:5555 (Celery monitoring)

### **Logs Location**
- Container logs: `docker logs <container_name>`
- Nginx access logs: Inside nginx container at `/var/log/nginx/access.log`
- API logs: Structured JSON logs in container stdout

## 🚨 Troubleshooting

### **Frontend Not Loading**
```bash
# Check if frontend container is running
docker ps | grep frontend

# Check frontend logs
docker logs iconextractor_frontend

# Rebuild frontend if needed
docker-compose -f docker-compose.production.yml build frontend
docker-compose -f docker-compose.production.yml up -d frontend
```

### **API Connection Issues**
```bash
# Test API directly
curl http://localhost:8000/health

# Test through nginx
curl http://localhost/api/v1/health

# Check nginx configuration
docker exec iconextractor_nginx nginx -t
```

### **Celery Worker Issues**
```bash
# Once psycopg2 is fixed, check workers
docker logs iconextractor-celery_worker-1

# Scale workers
docker-compose -f docker-compose.production.yml up -d --scale celery_worker=4
```

## 🔐 Security Notes

1. **Change Default Passwords**:
   - PostgreSQL: Currently using `admin123`
   - Flower: Currently using `admin/admin`
   - Update in `.env.production`

2. **API Authentication**:
   - Currently no API key required
   - To enable, create API keys in database

3. **HTTPS Setup**:
   - Add SSL certificates to `./ssl/` directory
   - Update nginx.production.conf for HTTPS

## 📈 Next Steps

1. **Fix Celery Workers**: Rebuild with psycopg2-binary
2. **Enable API Authentication**: Create and use API keys
3. **Configure HTTPS**: Add SSL certificates
4. **Set Up Monitoring**: Configure Prometheus/Grafana
5. **Backup Strategy**: Set up automated database backups

---

**Current Status**: Frontend ✅ | API ✅ | Database ✅ | Background Jobs ❌  
**Version**: 2.0.0  
**Last Updated**: 2025-07-17