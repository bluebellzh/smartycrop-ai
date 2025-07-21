# Icon Extractor Pro - Production Deployment Guide

This guide covers the complete production deployment of Icon Extractor Pro using the stateless architecture.

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Architecture](#architecture)
4. [Initial Setup](#initial-setup)
5. [Deployment](#deployment)
6. [Operations](#operations)
7. [Monitoring](#monitoring)
8. [Troubleshooting](#troubleshooting)

## Overview

Icon Extractor Pro production deployment features:
- **Stateless Architecture**: No persistent file storage, all processing in memory
- **High Availability**: Multiple workers, load balancing, health checks
- **Auto-scaling**: Horizontal scaling for API and workers
- **Monitoring**: Prometheus + Grafana with alerts
- **Security**: API key authentication, rate limiting, SSL/TLS
- **Zero-downtime Updates**: Rolling deployments

## Prerequisites

### System Requirements
- Docker 20.10+
- Docker Compose 1.29+
- 8GB+ RAM (minimum)
- 50GB+ disk space
- Ubuntu 20.04+ or similar Linux distribution

### Optional Requirements
- AWS CLI (for S3 backups)
- SSL certificates for HTTPS
- SMTP server for alerts

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Nginx     │────▶│  API (x3)   │────▶│ PostgreSQL  │
│  (Reverse   │     │  FastAPI    │     │ (Metadata)  │
│   Proxy)    │     └─────────────┘     └─────────────┘
└─────────────┘            │                    
       │                   │            ┌─────────────┐
       │            ┌─────────────┐     │   Redis     │
       └───────────▶│   Celery    │────▶│  (Cache &   │
                    │  Workers     │     │   Queue)    │
                    │    (x4)      │     └─────────────┘
                    └─────────────┘

Stateless Processing:
- Temporary files in /tmp with auto-cleanup
- Results streamed directly to clients
- Optional Redis caching (5min TTL)
```

## Initial Setup

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/iconExtractor.git
cd iconExtractor
```

### 2. Configure Environment
```bash
# Copy example configuration
cp .env.example .env.production

# Edit production settings
nano .env.production
```

Key settings to configure:
```env
# Database
DB_PASSWORD=<strong-password>
DB_NAME=iconextractor
DB_USER=postgres

# Redis
REDIS_MAX_MEMORY=2gb

# API Settings
API_PORT=8000
SECRET_KEY=<generate-with-openssl-rand-hex-32>
STORAGE_MODE=stateless

# Monitoring
ENABLE_MONITORING=true
PROMETHEUS_ENABLED=true

# SSL (if using custom certificates)
SSL_CERT_PATH=/path/to/cert.pem
SSL_KEY_PATH=/path/to/key.pem

# Backup (optional)
BACKUP_S3_BUCKET=your-backup-bucket
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

### 3. SSL Setup (for HTTPS)
```bash
# Create SSL directory
mkdir -p ssl

# Option 1: Use Let's Encrypt
# Install certbot and generate certificates

# Option 2: Use existing certificates
cp /path/to/cert.pem ssl/cert.pem
cp /path/to/key.pem ssl/key.pem
```

### 4. Prepare AI Models
```bash
# Download AI models (if not included)
python scripts/download_models.py
```

## Deployment

### Initial Deployment
```bash
# Run the deployment script with initialization
./deploy-production.sh --init

# This will:
# 1. Check prerequisites
# 2. Build Docker images
# 3. Initialize database
# 4. Start all services
# 5. Create initial API key
```

### Verify Deployment
```bash
# Check service health
curl http://localhost/health

# View running services
docker-compose -f docker-compose.production.yml ps

# Check logs
docker-compose -f docker-compose.production.yml logs -f
```

## Operations

### Service Management

**Start Services:**
```bash
./deploy-production.sh
```

**Stop Services:**
```bash
./stop-production.sh
```

**Update Deployment (Zero-downtime):**
```bash
./update-production.sh
```

**View Logs:**
```bash
# All services
docker-compose -f docker-compose.production.yml logs -f

# Specific service
docker-compose -f docker-compose.production.yml logs -f api
```

### API Key Management

**Create API Key:**
```bash
docker-compose -f docker-compose.production.yml exec api \
  python manage_api_keys.py create "client-name" --rate-limit 100
```

**List API Keys:**
```bash
docker-compose -f docker-compose.production.yml exec api \
  python manage_api_keys.py list
```

**Deactivate API Key:**
```bash
docker-compose -f docker-compose.production.yml exec api \
  python manage_api_keys.py deactivate <key-id>
```

### Backup and Restore

**Create Backup:**
```bash
./backup-production.sh
```

**Restore from Backup:**
```bash
./restore-production.sh <backup-name>
```

**Automated Backups (via cron):**
```bash
# Add to crontab
0 2 * * * /path/to/iconExtractor/backup-production.sh
```

### Scaling

**Scale API instances:**
```bash
docker-compose -f docker-compose.production.yml up -d --scale api=5
```

**Scale Celery workers:**
```bash
docker-compose -f docker-compose.production.yml up -d --scale celery_worker=8
```

## Monitoring

### Access Monitoring Tools
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Flower**: http://localhost:5555
- **Alertmanager**: http://localhost:9093

### Key Metrics to Monitor
1. **API Performance**
   - Request rate
   - Error rate (target: <1%)
   - Response time (p95 target: <2s)

2. **Job Processing**
   - Jobs per minute
   - Success rate (target: >95%)
   - Processing time by mode

3. **System Resources**
   - CPU usage (<80%)
   - Memory usage (<90%)
   - Disk usage (<85%)
   - Temp file count

4. **Cache Performance**
   - Hit rate (target: >50%)
   - Redis memory usage

### Alert Configuration

Alerts are pre-configured for:
- High error rates
- Slow response times
- Service downtime
- Resource exhaustion
- Job failures

Configure alert notifications in `alertmanager.yml`:
```yaml
receivers:
  - name: 'critical'
    email_configs:
      - to: 'ops@example.com'
        from: 'alerts@example.com'
        smarthost: 'smtp.example.com:587'
```

## API Usage

### Authentication
All API requests require authentication:
```bash
curl -H "Authorization: Bearer ik_your_api_key_here" \
  http://localhost/api/v1/extractions/
```

### Processing Modes

**Icon Extraction:**
```bash
curl -X POST \
  -H "Authorization: Bearer ik_your_api_key" \
  -F "file=@screenshot.png" \
  -F "mode=icon" \
  -F "grid_rows=3" \
  -F "grid_cols=3" \
  http://localhost/api/v1/extractions/
```

**Portrait Mode (Background Removal):**
```bash
curl -X POST \
  -H "Authorization: Bearer ik_your_api_key" \
  -F "file=@photo.jpg" \
  -F "mode=portrait" \
  -F "background_type=transparent" \
  http://localhost/api/v1/extractions/
```

**Object Mode:**
```bash
curl -X POST \
  -H "Authorization: Bearer ik_your_api_key" \
  -F "file=@product.jpg" \
  -F "mode=object" \
  -F "background_type=blur" \
  -F "blur_intensity=15" \
  http://localhost/api/v1/extractions/
```

### WebSocket Updates
```javascript
const ws = new WebSocket('ws://localhost/ws/jobs/job-id');
ws.onmessage = (event) => {
  const update = JSON.parse(event.data);
  console.log(`Progress: ${update.progress}% - ${update.message}`);
};
```

## Troubleshooting

### Common Issues

**1. API Returns 404:**
- Check if services are running: `docker-compose ps`
- Verify Nginx configuration
- Check API logs for errors

**2. Jobs Stuck in Queue:**
- Check Celery workers: `docker-compose logs celery_worker`
- Verify Redis connection
- Check queue depth in Flower UI

**3. High Memory Usage:**
- Check temp file cleanup service
- Verify AI models are loaded correctly
- Review cache eviction settings

**4. Slow Processing:**
- Check CPU usage on workers
- Verify AI model performance
- Consider scaling workers

### Debug Commands

```bash
# Check database connection
docker-compose exec api python -c "from app.core.database import test_connection; test_connection()"

# Check Redis connection
docker-compose exec redis redis-cli ping

# View queue status
docker-compose exec redis redis-cli llen celery

# Manual cleanup of temp files
docker-compose exec api python -m app.services.cleanup_service

# Export metrics for analysis
curl http://localhost:9090/api/v1/query?query=up > metrics.json
```

### Recovery Procedures

**Database Recovery:**
```bash
# Stop services
./stop-production.sh

# Restore from backup
./restore-production.sh iconextractor_backup_20240115_120000

# Start services
./deploy-production.sh
```

**Clear Redis Cache:**
```bash
docker-compose exec redis redis-cli FLUSHDB
```

**Reset Celery Queues:**
```bash
docker-compose exec redis redis-cli DEL celery
docker-compose restart celery_worker celery_beat
```

## Security Best Practices

1. **API Keys**
   - Rotate keys regularly
   - Use appropriate rate limits
   - Monitor usage patterns

2. **Network Security**
   - Use HTTPS in production
   - Restrict metrics endpoint access
   - Configure firewall rules

3. **Data Protection**
   - No persistent file storage
   - Automatic cleanup of temp files
   - Encrypted backups

4. **Updates**
   - Regular security updates
   - Monitor CVE databases
   - Test updates in staging first

## Performance Tuning

### API Optimization
```env
# Increase worker threads
UVICORN_WORKERS=4
UVICORN_THREADS=2

# Connection pooling
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40
```

### Celery Optimization
```env
# Increase concurrency
CELERY_CONCURRENCY=8

# Prefetch optimization
CELERY_PREFETCH_MULTIPLIER=4
```

### Redis Optimization
```env
# Memory policy
REDIS_MAXMEMORY_POLICY=allkeys-lru

# Persistence (disable for better performance)
REDIS_SAVE=""
```

## Maintenance

### Regular Tasks
- **Daily**: Check monitoring dashboards, review alerts
- **Weekly**: Review API usage, check disk space
- **Monthly**: Update dependencies, rotate API keys
- **Quarterly**: Performance review, capacity planning

### Health Checks
The system includes multiple health check endpoints:
- `/health` - Basic health check
- `/ready` - Readiness probe
- `/live` - Liveness probe
- `/api/v1/monitoring/health/detailed` - Detailed health status

## Support

For issues or questions:
1. Check logs first
2. Review monitoring metrics
3. Consult troubleshooting section
4. Create GitHub issue with:
   - Error messages
   - Relevant logs
   - Steps to reproduce