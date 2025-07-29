# Production Deployment Guide

This guide documents the production deployment of iconExtractor with full AI background removal capabilities.

## 🚀 Production Architecture

### System Components

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│                     │     │                     │     │                     │
│    Nginx Proxy      │────▶│   FastAPI Server    │────▶│  Celery Workers     │
│    (Port 80/443)    │     │    (Port 8000)      │     │   (Background)      │
│                     │     │                     │     │                     │
└─────────────────────┘     └─────────────────────┘     └─────────────────────┘
            │                           │                           │
            │                           ▼                           ▼
            │               ┌─────────────────────┐     ┌─────────────────────┐
            │               │                     │     │                     │
            └──────────────▶│    PostgreSQL       │     │       Redis         │
                            │   (Metadata DB)      │     │   (Cache/Queue)     │
                            │                     │     │                     │
                            └─────────────────────┘     └─────────────────────┘
                                                                    │
                                                                    ▼
                                                        ┌─────────────────────┐
                                                        │                     │
                                                        │   Local Storage     │
                                                        │  (Temp Files)       │
                                                        │                     │
                                                        └─────────────────────┘
```

### Docker Services

| Service | Container Name | Port | Description |
|---------|---------------|------|-------------|
| **nginx** | iconextractor_nginx | 80, 443 | Reverse proxy and load balancer |
| **api** | iconextractor_api | 8000 | FastAPI application server |
| **celery_worker** | iconextractor-celery_worker-1 | - | Background job processor |
| **celery_beat** | iconextractor_beat | - | Scheduled task scheduler |
| **flower** | iconextractor_flower | 5555 | Celery monitoring UI |
| **postgres** | iconextractor_postgres | 5432 | PostgreSQL database |
| **redis** | iconextractor_redis | 6379 | Redis cache and message broker |
| **cleanup** | iconextractor_cleanup | - | Temporary file cleanup service |

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum (16GB recommended)
- 10GB free disk space
- Ports 80, 443, 5555 available

## 🔧 Configuration

### Environment Variables

All configuration is stored in a single `.env` file:

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://postgres:admin123@postgres:5432/iconextractor
DB_USER=postgres
DB_PASSWORD=admin123
DB_NAME=iconextractor

# Redis Configuration
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# Storage Configuration (Stateless)
STORAGE_BACKEND=local
STORAGE_MODE=stateless
TEMP_DIR=/tmp/iconextractor
MAX_PROCESSING_TIME=300
ENABLE_RESULT_CACHE=true
CACHE_TTL=300

# AI Models Configuration
ENABLE_AI_MODELS=true
AI_MODELS_PATH=/tmp/iconextractor/models
REMBG_MODEL=u2net
PORTRAIT_MODEL=u2netp

# API Configuration
SECRET_KEY=change_this_secret_key_for_production
JWT_SECRET_KEY=change_this_jwt_secret_key
```

### Database Schema

The production system uses PostgreSQL with the following key tables:

- `extraction_jobs` - Job metadata and status
- `api_keys` - API authentication
- `batch_jobs` - Batch processing jobs
- `webhook_deliveries` - Webhook delivery tracking

Enums are defined in UPPERCASE:
- `jobstatusenum`: PENDING, PROCESSING, COMPLETED, FAILED, CANCELLED
- `processingstep`: REMOVE, APPLY, SINGLE

### Database Architecture (v2.0.0+)

The system uses a **dual database architecture** to solve the SQLAlchemy greenlet/async issue:

#### **FastAPI (Async Operations)**
- **Engine**: `create_async_engine` with `asyncpg` driver
- **Sessions**: `AsyncSession` for web requests
- **Connection Pool**: Optimized for async I/O operations
- **Usage**: API endpoints, WebSocket connections

#### **Celery Workers (Sync Operations)**
- **Engine**: `create_engine` with `psycopg2` driver (sync)
- **Sessions**: `Session` for background tasks
- **Connection Pool**: Separate pool for worker processes
- **Usage**: Background removal, extraction, webhook, cleanup tasks

#### **Database URL Configuration**
```python
# FastAPI (async)
DATABASE_URL = "postgresql+asyncpg://postgres:admin123@postgres:5432/iconextractor"

# Celery workers (sync) - automatically converted
SYNC_DATABASE_URL = "postgresql://postgres:admin123@postgres:5432/iconextractor"
```

This architecture ensures:
- ✅ **No greenlet/async conflicts** in Celery tasks
- ✅ **Optimal performance** for both web and background operations
- ✅ **Reliable background removal** task execution
- ✅ **Separate connection pools** prevent resource conflicts

## 🚀 Deployment Steps

### 1. Initial Setup

```bash
# Clone repository
git clone https://github.com/yourusername/iconExtractor.git
cd iconExtractor

# Configure .env with your production settings
# The file contains comments indicating which values to change
vim .env
```

### 2. Build and Start Services

```bash
# Build Docker images
docker-compose -f docker-compose.production.yml build

# Start all services
docker-compose -f docker-compose.production.yml up -d

# Check service status
docker-compose -f docker-compose.production.yml ps
```

### 3. Initialize Database

```bash
# Run database migrations
docker-compose -f docker-compose.production.yml exec api alembic upgrade head

# Verify database
docker-compose -f docker-compose.production.yml exec postgres psql -U postgres -d iconextractor -c "\dt"
```

### 4. Create API Key

```bash
# Generate API key for authentication
docker-compose -f docker-compose.production.yml exec api python -c "
import asyncio
from app.core.auth import generate_api_key, hash_api_key
from app.models.database import Base, ApiKey
from app.core.config import get_settings
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

async def create_key():
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    db = async_session()
    
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)
    
    api_key_obj = ApiKey(
        name='production-key',
        key_hash=key_hash,
        rate_limit=1000,
        is_active=True
    )
    
    db.add(api_key_obj)
    await db.commit()
    await db.close()
    
    print(f'API Key: {api_key}')

asyncio.run(create_key())
"
```

## 🔌 API Usage

### Background Removal

```bash
# Remove background from image
curl -X POST "http://localhost/api/v1/extractions/remove-background" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@image.png"

# Response:
{
  "job_id": "c94f917a-f996-469d-a938-e412b07a7b3a",
  "status": "PENDING",
  "created_at": "2025-07-17T14:37:28.585160",
  "estimated_completion": "2025-07-17T14:37:58.609773"
}

# Check job status
curl -X GET "http://localhost/api/v1/extractions/c94f917a-f996-469d-a938-e412b07a7b3a" \
  -H "Authorization: Bearer YOUR_API_KEY"

# Apply new background
curl -X POST "http://localhost/api/v1/extractions/apply-background" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "c94f917a-f996-469d-a938-e412b07a7b3a",
    "background_config": {
      "background_type": "COLOR",
      "color": "#FFFFFF"
    }
  }'
```

### Icon Extraction

```bash
# Extract icons from grid
curl -X POST "http://localhost/api/v1/extractions/" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@sprite_sheet.png" \
  -F "grid_rows=4" \
  -F "grid_cols=4"
```

## 📊 Monitoring

### Service Health

```bash
# Check API health
curl http://localhost/api/v1/health

# View logs
docker-compose -f docker-compose.production.yml logs -f api
docker-compose -f docker-compose.production.yml logs -f celery_worker

# Monitor Celery tasks
# Visit http://localhost:5555 (admin/admin)
```

### Database Monitoring

```bash
# Connect to PostgreSQL
docker-compose -f docker-compose.production.yml exec postgres psql -U postgres -d iconextractor

# Check job statistics
SELECT status, COUNT(*) FROM extraction_jobs GROUP BY status;
SELECT processing_step, COUNT(*) FROM extraction_jobs GROUP BY processing_step;
```

### Redis Monitoring

```bash
# Connect to Redis
docker-compose -f docker-compose.production.yml exec redis redis-cli

# Check queue sizes
LLEN celery
LLEN extraction
LLEN webhook
```

## 🔄 Maintenance

### Backup Database

```bash
# Create backup
docker-compose -f docker-compose.production.yml exec postgres pg_dump -U postgres iconextractor > backup_$(date +%Y%m%d).sql

# Restore backup
docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres iconextractor < backup_20250717.sql
```

### Update Services

```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.production.yml build
docker-compose -f docker-compose.production.yml up -d
```

### Clean Up

```bash
# Remove old files (automatic after 24h)
docker-compose -f docker-compose.production.yml exec cleanup python -m app.services.cleanup_service

# Clean Docker resources
docker system prune -a
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Celery Worker Connection Issues
```bash
# Check Redis connection
docker-compose -f docker-compose.production.yml exec celery_worker env | grep CELERY

# Restart worker
docker-compose -f docker-compose.production.yml restart celery_worker
```

#### 2. Database Connection Errors
```bash
# Check PostgreSQL status
docker-compose -f docker-compose.production.yml exec postgres pg_isready -U postgres

# Check database logs
docker-compose -f docker-compose.production.yml logs postgres
```

#### 3. SQLAlchemy Greenlet/Async Errors (FIXED in v2.0.0)
```bash
# These errors have been resolved with the sync database fix:
# - "Cannot use AsyncSession with sync code"
# - "greenlet_spawn has not been called"
# - Background removal tasks failing with async context issues

# If you encounter these errors, ensure you're using the latest version
git pull origin main
docker-compose -f docker-compose.production.yml build --no-cache
docker-compose -f docker-compose.production.yml up -d

# Test the sync database fix
docker-compose -f docker-compose.production.yml exec api python test_sync_database_fix.py
```

#### 4. Background Removal Task Failures
```bash
# Check Celery worker logs for background removal errors
docker-compose -f docker-compose.production.yml logs celery_worker | grep background

# Check job status in database
docker-compose -f docker-compose.production.yml exec postgres psql -U postgres -d iconextractor -c "
SELECT id, status, error_message, processing_step 
FROM extraction_jobs 
WHERE processing_step = 'REMOVE' 
ORDER BY created_at DESC 
LIMIT 10;"

# Test background removal directly
docker-compose -f docker-compose.production.yml exec api python ai_background_remover_lite.py portrait.jpeg -o test_output.png
```

#### 5. AI Model Loading Issues
```bash
# Check AI models
docker-compose -f docker-compose.production.yml exec api ls -la /root/.u2net/

# Download models manually if needed
docker-compose -f docker-compose.production.yml exec api python -c "import rembg; rembg.remove(rembg.new_session())"
```

#### 6. Storage Issues
```bash
# Check disk space
docker-compose -f docker-compose.production.yml exec api df -h /tmp/iconextractor

# Clean temporary files
docker-compose -f docker-compose.production.yml exec api find /tmp/iconextractor -type f -mtime +1 -delete
```

## 🔒 Security

### API Key Management

```bash
# List API keys
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py list

# Create new key
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py create "key-name" -r 1000

# Deactivate key
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py deactivate KEY_ID
```

### Network Security

- All services communicate through Docker internal network
- Only Nginx and Flower ports are exposed
- Database is not accessible from outside
- Use HTTPS in production (configure SSL in nginx.production.conf)

## 📈 Performance Tuning

### API Performance

```bash
# Adjust worker count in docker-compose.yml
environment:
  - CELERY_CONCURRENCY=8  # Increase for more parallel processing
  
# Adjust API workers
command: uvicorn app.main:app --workers 4
```

### Database Performance

```sql
-- Add indexes for common queries
CREATE INDEX idx_jobs_created_at ON extraction_jobs(created_at DESC);
CREATE INDEX idx_jobs_api_key_status ON extraction_jobs(api_key_id, status);
```

### Redis Performance

```bash
# Adjust memory limit in docker-compose.yml
command: redis-server --maxmemory 4gb --maxmemory-policy allkeys-lru
```

## 🎯 Production Checklist

- [ ] Change default passwords in .env file
- [ ] Configure SSL certificates for HTTPS
- [ ] Set up regular database backups
- [ ] Configure monitoring and alerting
- [ ] Set appropriate resource limits
- [ ] Enable log aggregation
- [ ] Configure firewall rules
- [ ] Set up health check monitoring
- [ ] Document API keys and access
- [ ] Test disaster recovery procedures

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Celery Best Practices](https://docs.celeryproject.org/en/stable/userguide/tasks.html)
- [PostgreSQL Tuning](https://wiki.postgresql.org/wiki/Tuning_Your_PostgreSQL_Server)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
- [Nginx Configuration](https://nginx.org/en/docs/)

---

**Last Updated**: 2025-07-17
**Version**: 1.0.0
**Status**: Production Ready ✅