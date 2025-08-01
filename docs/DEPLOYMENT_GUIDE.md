# Icon Extractor Pro - Deployment Guide

This guide covers deployment options for Icon Extractor Pro, including both production and lite deployments.

## Table of Contents
- [Overview](#overview)
- [Deployment Options](#deployment-options)
- [Production Deployment](#production-deployment)
- [Lite Deployment](#lite-deployment)
- [Configuration](#configuration)
- [Monitoring & Maintenance](#monitoring--maintenance)
- [Troubleshooting](#troubleshooting)
- [Migration Guide](#migration-guide)

## Overview

Icon Extractor Pro supports two deployment modes:

1. **Production Mode**: Full-featured deployment with PostgreSQL, Redis, Celery, and Nginx
2. **Lite Mode**: Lightweight deployment with SQLite and local processing

### Processing Modes

The system now supports 3 processing modes (previously 4):
- **Icon Extraction**: Extract icons from grid layouts
- **Portrait Removal**: Remove backgrounds from portraits
- **Object Segmentation**: Segment objects from complex backgrounds

Background replacement is now a two-phase process rather than a separate mode.

## Deployment Options

### Quick Comparison

| Feature | Production | Lite |
|---------|------------|------|
| **Database** | PostgreSQL | SQLite |
| **Cache** | Redis | In-memory |
| **Queue** | Celery + Redis | Subprocess |
| **Storage** | S3/R2/Local | Local only |
| **WebSocket** | Optional | Disabled |
| **Scalability** | High | Limited |
| **Setup Time** | 10 mins | 2 mins |
| **Resource Usage** | High | Low |

## Production Deployment

### Prerequisites

- Docker & Docker Compose
- 4GB+ RAM (8GB recommended)
- 10GB+ disk space
- Ports 80, 8000, 5432, 6379, 5555 available

### Quick Start

1. **Clone the repository**:
```bash
git clone https://github.com/YOUR_USERNAME/iconExtractor.git
cd iconExtractor
```

2. **Configure environment file**:
```bash
# The .env file contains all configuration
# with comments indicating which values to change for production
vim .env
```

3. **Set production values in `.env`**:
```bash
# Database
DB_NAME=iconextractor
DB_USER=postgres
DB_PASSWORD=your_secure_password_here
DB_HOST=postgres
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# API Configuration
SECRET_KEY=your-secret-key-change-this-in-production
API_KEY=ik_dev_test_key_1234567890123456
API_BASE_URL=http://localhost

# Storage (Local by default)
STORAGE_BACKEND=local
STORAGE_LOCAL_PATH=/tmp/iconextractor

# Optional S3/R2 Configuration
# S3_BUCKET_NAME=your-bucket
# S3_ACCESS_KEY_ID=your-access-key
# S3_SECRET_ACCESS_KEY=your-secret-key
# S3_ENDPOINT_URL=https://your-endpoint.r2.cloudflarestorage.com

# Frontend
VITE_API_BASE_URL=http://localhost/api/v1
VITE_DISABLE_WEBSOCKET=true
VITE_MODE_COUNT=3
```

4. **Start production deployment**:
```bash
./start-production.sh

# Or manually:
docker-compose -f docker-compose.production.yml up -d
```

5. **Verify deployment**:
```bash
# Check all services are running
docker-compose -f docker-compose.production.yml ps

# Check API health
curl http://localhost/api/v1/health

# Access services:
# - Frontend: http://localhost
# - API: http://localhost/api/v1
# - API Docs: http://localhost/api/docs (disabled in production for security)
# - Flower (Celery monitoring): http://localhost:5555 (admin/admin)
```

### Production Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│     Nginx       │────▶│   FastAPI       │────▶│  PostgreSQL     │
│   (Port 80)     │     │  (Port 8000)    │     │  (Port 5432)    │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                       │                        
         │                       │                        
         ▼                       ▼                        
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│  React Frontend │     │  Celery Workers │────▶│     Redis       │
│   (Port 3000)   │     │   (Background)   │     │  (Port 6379)    │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

### Managing API Keys

1. **Create API key**:
```bash
# Using the management script
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py create "My App"

# Or via API
curl -X POST http://localhost/api/v1/api-keys \
  -H "Content-Type: application/json" \
  -d '{"name": "My App"}'
```

2. **List API keys**:
```bash
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py list
```

3. **Use API key in requests**:
```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
  http://localhost/api/v1/extractions
```

### Scaling

1. **Scale Celery workers**:
```bash
docker-compose -f docker-compose.production.yml up -d --scale celery_worker=4
```

2. **Scale API instances**:
```bash
docker-compose -f docker-compose.production.yml up -d --scale api=3
```

## Lite Deployment

### Prerequisites

- Python 3.8+
- Node.js 14+
- 2GB+ RAM
- 2GB+ disk space

### Quick Start

1. **Clone and setup**:
```bash
git clone https://github.com/YOUR_USERNAME/iconExtractor.git
cd iconExtractor
```

2. **Start lite deployment**:
```bash
./start-lite.sh
```

3. **Access the application**:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs (only in development)

### Lite Architecture

```
┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │
│  React Frontend │────▶│    FastAPI      │
│  (Port 3000)    │     │  (Port 8000)    │
│                 │     │                 │
└─────────────────┘     └─────┬───────────┘
                               │
                               ▼
                      ┌─────────────────┐
                      │                 │
                      │     SQLite      │
                      │   (Local DB)    │
                      │                 │
                      └─────────────────┘
```

## Configuration

### Environment Variables

#### Core Settings
- `DB_NAME`: Database name (production only)
- `DB_USER`: Database user (production only)
- `DB_PASSWORD`: Database password (production only)
- `SECRET_KEY`: Application secret key
- `API_KEY`: Default API key for development

#### Storage Settings
- `STORAGE_BACKEND`: Storage backend (`local`, `s3`, `r2`)
- `STORAGE_LOCAL_PATH`: Local storage path
- `S3_BUCKET_NAME`: S3/R2 bucket name
- `S3_ACCESS_KEY_ID`: S3/R2 access key
- `S3_SECRET_ACCESS_KEY`: S3/R2 secret key
- `S3_ENDPOINT_URL`: S3/R2 endpoint URL

#### Frontend Settings
- `VITE_API_BASE_URL`: API base URL for frontend
- `VITE_DISABLE_WEBSOCKET`: Disable WebSocket connections
- `VITE_MODE_COUNT`: Number of processing modes (3)

### Nginx Configuration

The production deployment includes Nginx as a reverse proxy. Key features:
- SSL termination (when configured)
- Request routing
- Static file serving
- Load balancing
- Rate limiting

To customize Nginx configuration, edit `nginx.production.conf`.

### Security Configuration

**OpenAPI Documentation Security (v2.3.0)**:
- API documentation endpoints are automatically disabled in production
- Set `ENVIRONMENT=production` in your `.env` file
- This prevents exposure of:
  - `/api/openapi.json` - OpenAPI schema
  - `/api/docs` - Swagger UI
  - `/api/redoc` - ReDoc interface

**Other Security Best Practices**:
- Use strong passwords for database and Redis
- Enable SSL/TLS for all production traffic
- Implement rate limiting on API endpoints
- Regularly update Docker images
- Use secrets management for sensitive data
- Enable audit logging for admin actions

## Monitoring & Maintenance

### Health Checks

1. **API Health**:
```bash
curl http://localhost/api/v1/health
```

2. **Database Health**:
```bash
docker-compose -f docker-compose.production.yml exec postgres pg_isready
```

3. **Redis Health**:
```bash
docker-compose -f docker-compose.production.yml exec redis redis-cli ping
```

### Logs and Task Monitoring

#### Viewing Container Logs

1. **View all logs with timestamps**:
```bash
docker-compose -f docker-compose.production.yml logs -f
docker-compose logs -f  # For development
```

2. **View specific service logs**:
```bash
# Production
docker-compose -f docker-compose.production.yml logs api --tail 100
docker-compose -f docker-compose.production.yml logs celery_worker --tail 50
docker-compose -f docker-compose.production.yml logs celery_beat --tail 20
docker-compose -f docker-compose.production.yml logs flower --tail 30

# Development
docker compose logs api --tail 100        # Last 100 lines of API logs
docker compose logs worker --tail 50      # Last 50 lines of worker logs
docker compose logs beat --tail 20        # Last 20 lines of scheduler logs
docker compose logs flower --tail 30      # Last 30 lines of Flower logs
```

3. **Follow logs in real-time**:
```bash
docker compose logs -f worker             # Stream worker logs
docker compose logs -f api worker         # Stream multiple services
docker compose logs -t worker             # With timestamps
```

4. **Filter logs by time**:
```bash
docker compose logs --since 10m           # Last 10 minutes
docker compose logs --since 2025-07-22    # Since specific date
```

#### Monitoring Celery Tasks

**1. Using Flower Web Interface (Recommended)**
- Access at: http://localhost:5555
- Features:
  - Real-time task monitoring
  - Worker status and performance metrics
  - Task success/failure rates
  - Queue lengths and backlogs
  - Task execution times
  - Worker pool management

**2. Using Celery CLI Commands**
```bash
# Inspect active tasks
docker compose exec worker celery -A worker.celery_app inspect active

# Check scheduled tasks
docker compose exec worker celery -A worker.celery_app inspect scheduled

# View task stats
docker compose exec worker celery -A worker.celery_app inspect stats

# List registered tasks
docker compose exec worker celery -A worker.celery_app inspect registered

# Check worker availability
docker compose exec worker celery -A worker.celery_app inspect ping

# Get task count by state
docker compose exec worker celery -A worker.celery_app inspect count
```

**3. Monitoring Task Queues**
```bash
# Check Redis queue lengths
docker compose exec redis redis-cli -n 1 LLEN celery

# Monitor Redis commands in real-time
docker compose exec redis redis-cli monitor | grep celery

# View task results
docker compose exec redis redis-cli -n 2 KEYS "celery-task-meta-*"

# Get specific task result
docker compose exec redis redis-cli -n 2 GET "celery-task-meta-YOUR-TASK-ID"
```

#### Debugging Failed Tasks

```bash
# View failed task details in worker logs
docker compose logs worker | grep ERROR
docker compose logs worker | grep CRITICAL

# Check specific task by ID
docker compose exec redis redis-cli -n 2 GET "celery-task-meta-YOUR-TASK-ID"

# List all failed tasks
docker compose exec worker celery -A worker.celery_app inspect failed

# Purge all pending tasks (use with caution!)
docker compose exec worker celery -A worker.celery_app purge

# Retry failed tasks
docker compose exec worker celery -A worker.celery_app inspect retry
```

#### Monitoring Background Jobs

```bash
# Check extraction job status from database
docker compose exec api python -c "
from app.models.database import SessionLocal
from app.models.schemas import ExtractionJob
db = SessionLocal()
jobs = db.query(ExtractionJob).order_by(ExtractionJob.created_at.desc()).limit(5).all()
for job in jobs:
    print(f'{job.id}: {job.status} - {job.created_at}')
db.close()
"

# Monitor cleanup tasks
docker compose logs beat | grep cleanup

# Check webhook notifications
docker compose logs worker | grep webhook

# View scheduled cleanup tasks
docker compose exec worker celery -A worker.celery_app inspect scheduled | grep cleanup
```

### Backup & Restore

1. **Backup database**:
```bash
./backup-production.sh
```

2. **Restore database**:
```bash
./restore-production.sh backup_file.sql
```

### Monitoring Tools

1. **Flower (Celery monitoring)**:
- URL: http://localhost:5555
- Credentials: admin/admin
- Features: Task monitoring, worker status, queue inspection

2. **Database queries**:
```bash
docker-compose -f docker-compose.production.yml exec postgres psql -U postgres -d iconextractor
```

3. **Redis monitoring**:
```bash
docker-compose -f docker-compose.production.yml exec redis redis-cli monitor
```

## Troubleshooting

### Common Issues

#### 1. API Returns 403 Forbidden
**Cause**: Missing or invalid API key
**Solution**:
```bash
# Create API key
docker-compose -f docker-compose.production.yml exec api python manage_api_keys.py create "Test Key"

# Use in requests
curl -H "Authorization: Bearer YOUR_API_KEY" http://localhost/api/v1/extractions
```

#### 2. Jobs Stay in PENDING Status
**Cause**: Celery workers not running
**Solution**:
```bash
# Check worker status
docker-compose -f docker-compose.production.yml ps celery_worker

# Restart workers
docker-compose -f docker-compose.production.yml restart celery_worker

# Check worker logs
docker-compose -f docker-compose.production.yml logs -f celery_worker
```

#### 3. WebSocket Connection Errors
**Note**: Production deployment has WebSocket disabled by default. This is normal and doesn't affect functionality.

#### 4. Storage Permission Issues
**Cause**: Incorrect permissions on storage directory
**Solution**:
```bash
# Fix permissions
sudo chown -R 1000:1000 /tmp/iconextractor
chmod -R 755 /tmp/iconextractor
```

#### 5. Database Connection Issues
**Cause**: Database not initialized or connection parameters incorrect
**Solution**:
```bash
# Check database status
docker-compose -f docker-compose.production.yml exec postgres pg_isready

# Check connection
docker-compose -f docker-compose.production.yml exec api python -c "from app.core.database import engine; print('Database connected')"
```

### Performance Issues

1. **Slow Processing**:
```bash
# Scale workers
docker-compose -f docker-compose.production.yml up -d --scale celery_worker=4

# Monitor worker performance
docker-compose -f docker-compose.production.yml exec celery_worker celery -A worker.celery_app inspect stats
```

2. **High Memory Usage**:
```bash
# Check memory usage
docker stats

# Limit container memory in docker-compose.yml
services:
  api:
    mem_limit: 1g
```

3. **Database Performance**:
```sql
-- Check slow queries
SELECT query, calls, total_time, mean_time
FROM pg_stat_statements
ORDER BY total_time DESC
LIMIT 10;

-- Vacuum and analyze
VACUUM ANALYZE extraction_jobs;
```

## Migration Guide

### From 4-Mode to 3-Mode System

The system has been updated from 4 processing modes to 3:

**Old System (4 modes)**:
1. Icon Extraction
2. Background Removal
3. Background Replacement
4. Object Segmentation

**New System (3 modes)**:
1. Icon Extraction
2. Portrait Removal (combines old background removal)
3. Object Segmentation

**Background replacement** is now a two-phase process:
1. Remove background (`/api/v1/extractions/remove-background`)
2. Apply new background (`/api/v1/extractions/apply-background`)

### API Changes

1. **Mode parameter**: Now accepts `icon`, `portrait`, or `object`
2. **Background operations**: Use separate endpoints for remove/apply
3. **WebSocket**: Disabled by default in production

### Database Migration

Run migrations to update the database schema:
```bash
docker-compose -f docker-compose.production.yml exec api alembic upgrade head
```

## Security Best Practices

1. **Use strong passwords** for database and Redis
2. **Rotate API keys** regularly
3. **Enable SSL/TLS** for production deployments
4. **Restrict database access** to application containers only
5. **Regular security updates** for all dependencies
6. **Monitor logs** for suspicious activity
7. **Implement rate limiting** for API endpoints

## Support

For issues or questions:
1. Check the [troubleshooting section](#troubleshooting)
2. Review logs for error messages
3. Create an issue on GitHub with:
   - Deployment type (production/lite)
   - Error messages
   - Steps to reproduce
   - Environment details