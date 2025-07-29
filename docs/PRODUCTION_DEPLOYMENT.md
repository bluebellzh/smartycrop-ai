# SmartyCrop - Production Deployment Guide

This guide covers deploying SmartyCrop to production environments.

## Table of Contents
- [Architecture Overview](#architecture-overview)
- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Docker Deployment](#docker-deployment)
- [Database Setup](#database-setup)
- [SSL Configuration](#ssl-configuration)
- [Scaling & Performance](#scaling--performance)
- [Monitoring](#monitoring)
- [Backup & Recovery](#backup--recovery)
- [Troubleshooting](#troubleshooting)

## Architecture Overview

SmartyCrop consists of:
- **Frontend**: Next.js 15 application
- **API**: FastAPI backend with async support
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Queue**: Celery with Redis broker
- **Storage**: S3-compatible object storage
- **Reverse Proxy**: Nginx

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- Domain names configured
- SSL certificates
- S3-compatible storage account
- SMTP server for emails

## Environment Setup

1. **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/smartycrop.git
cd smartycrop
```

2. **Configure environment file:**
```bash
# The .env file contains all configuration
# with comments indicating which values to change for production
vim .env
```

**Note**: This project uses a single `.env` file for all environments rather than separate `.env.development`, `.env.production` files. The `.env` file includes detailed comments indicating which values should be changed for production deployment.

3. **Configure environment variables:**

### Required Variables

```bash
# Database
DB_NAME=smartycrop
DB_USER=postgres
DB_PASSWORD=your-secure-password-here

# Redis
REDIS_PASSWORD=your-redis-password-here

# Security
SECRET_KEY=your-very-long-random-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here

# Domains
API_BASE_URL=https://api.smartycrop.ai
FRONTEND_URL=https://app.smartycrop.ai
NEXT_PUBLIC_API_URL=https://api.smartycrop.ai

# Storage (S3)
STORAGE_BACKEND=s3
S3_ACCESS_KEY_ID=your-s3-access-key
S3_SECRET_ACCESS_KEY=your-s3-secret-key
S3_BUCKET_NAME=smartycrop-storage
S3_REGION=us-east-1

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password
```

### Optional Variables

```bash
# OAuth (if using social login)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Monitoring
FLOWER_USER=admin
FLOWER_PASSWORD=your-flower-password
```

## Docker Deployment

1. **Build and start services:**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

2. **Check service status:**
```bash
docker-compose -f docker-compose.prod.yml ps
```

3. **View logs:**
```bash
docker-compose -f docker-compose.prod.yml logs -f
```

## Database Setup

1. **Run migrations:**
```bash
docker-compose -f docker-compose.prod.yml exec api alembic upgrade head
```

2. **Create admin user:**
```bash
docker-compose -f docker-compose.prod.yml exec api python << EOF
import asyncio
from app.services.user_service import user_service
from app.core.database import AsyncSessionLocal

async def create_admin():
    async with AsyncSessionLocal() as db:
        user = await user_service.create_user(
            db,
            email="admin@smartycrop.ai",
            password="your-admin-password",
            full_name="Admin User",
            role="admin"
        )
        print(f"Admin user created: {user.email}")

asyncio.run(create_admin())
EOF
```

## SSL Configuration

### Using Let's Encrypt

1. **Install certbot:**
```bash
docker run -it --rm --name certbot \
  -v /etc/letsencrypt:/etc/letsencrypt \
  -v /var/lib/letsencrypt:/var/lib/letsencrypt \
  -v /var/www/certbot:/var/www/certbot \
  certbot/certbot certonly \
  --webroot -w /var/www/certbot \
  -d smartycrop.ai \
  -d www.smartycrop.ai \
  -d api.smartycrop.ai \
  -d app.smartycrop.ai \
  --email admin@smartycrop.ai \
  --agree-tos \
  --no-eff-email
```

2. **Copy certificates:**
```bash
mkdir -p ./ssl
cp /etc/letsencrypt/live/smartycrop.ai/fullchain.pem ./ssl/
cp /etc/letsencrypt/live/smartycrop.ai/privkey.pem ./ssl/
```

3. **Auto-renewal:**
```bash
# Add to crontab
0 0 * * * docker run --rm --name certbot -v /etc/letsencrypt:/etc/letsencrypt -v /var/lib/letsencrypt:/var/lib/letsencrypt -v /var/www/certbot:/var/www/certbot certbot/certbot renew --quiet && docker-compose -f /path/to/docker-compose.prod.yml restart nginx
```

## Scaling & Performance

### Horizontal Scaling

1. **Scale workers:**
```bash
docker-compose -f docker-compose.prod.yml up -d --scale worker=4
```

2. **Scale API instances:**
```bash
docker-compose -f docker-compose.prod.yml up -d --scale api=3
```

### Performance Tuning

1. **PostgreSQL optimization:**
```sql
-- Adjust shared_buffers (25% of RAM)
ALTER SYSTEM SET shared_buffers = '1GB';

-- Increase work_mem for complex queries
ALTER SYSTEM SET work_mem = '16MB';

-- Enable query parallelization
ALTER SYSTEM SET max_parallel_workers_per_gather = 2;

-- Reload configuration
SELECT pg_reload_conf();
```

2. **Redis optimization:**
```bash
# Set max memory
docker-compose -f docker-compose.prod.yml exec redis redis-cli CONFIG SET maxmemory 2gb

# Set eviction policy
docker-compose -f docker-compose.prod.yml exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

## Monitoring

### Health Checks

1. **API health:**
```bash
curl https://api.smartycrop.ai/health
```

2. **Service monitoring:**
```bash
# Check all services
docker-compose -f docker-compose.prod.yml ps

# Check specific service
docker-compose -f docker-compose.prod.yml exec api curl localhost:8000/api/v1/health
```

### Prometheus & Grafana

1. **Add to docker-compose.prod.yml:**
```yaml
prometheus:
  image: prom/prometheus:latest
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
    - prometheus_data:/prometheus
  command:
    - '--config.file=/etc/prometheus/prometheus.yml'
    - '--storage.tsdb.path=/prometheus'
  networks:
    - smartycrop-network

grafana:
  image: grafana/grafana:latest
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=admin
  volumes:
    - grafana_data:/var/lib/grafana
  ports:
    - "3000:3000"
  networks:
    - smartycrop-network
```

2. **Configure prometheus.yml:**
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'api'
    static_configs:
      - targets: ['api:8000']
    metrics_path: '/metrics'
```

## Backup & Recovery

### Database Backup

1. **Manual backup:**
```bash
# Create backup
docker-compose -f docker-compose.prod.yml exec postgres \
  pg_dump -U postgres smartycrop > backup-$(date +%Y%m%d-%H%M%S).sql

# Compress backup
gzip backup-*.sql
```

2. **Automated backup script:**
```bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backups/postgres"
BACKUP_NAME="smartycrop-$(date +%Y%m%d-%H%M%S).sql"

mkdir -p $BACKUP_DIR

docker-compose -f docker-compose.prod.yml exec -T postgres \
  pg_dump -U postgres smartycrop > $BACKUP_DIR/$BACKUP_NAME

gzip $BACKUP_DIR/$BACKUP_NAME

# Keep only last 7 days
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete
```

3. **Add to crontab:**
```bash
0 2 * * * /path/to/backup.sh
```

### S3 Backup

```bash
# Sync S3 bucket to backup location
aws s3 sync s3://smartycrop-storage /backups/s3/ --delete
```

### Recovery

1. **Database recovery:**
```bash
# Stop API services
docker-compose -f docker-compose.prod.yml stop api worker beat

# Restore database
gunzip < backup-20240101-020000.sql.gz | \
  docker-compose -f docker-compose.prod.yml exec -T postgres \
  psql -U postgres smartycrop

# Start services
docker-compose -f docker-compose.prod.yml start api worker beat
```

## Troubleshooting

### Common Issues

**1. API not starting:**
```bash
# Check logs
docker-compose -f docker-compose.prod.yml logs api

# Common fixes:
# - Check database connection
# - Verify environment variables
# - Check port conflicts
```

**2. Workers not processing jobs:**
```bash
# Check worker status
docker-compose -f docker-compose.prod.yml exec api celery -A app.tasks.celery_app inspect active

# Check Redis connection
docker-compose -f docker-compose.prod.yml exec redis redis-cli ping
```

**3. Frontend build errors:**
```bash
# Rebuild frontend
docker-compose -f docker-compose.prod.yml build --no-cache frontend

# Check Next.js build logs
docker-compose -f docker-compose.prod.yml logs frontend
```

**4. Database connection errors:**
```bash
# Test connection
docker-compose -f docker-compose.prod.yml exec api python -c \
  "from app.core.database import engine; print('DB connection OK')"

# Check PostgreSQL logs
docker-compose -f docker-compose.prod.yml logs postgres
```

### Performance Issues

1. **Slow API responses:**
   - Check database query performance
   - Monitor Redis memory usage
   - Scale API instances

2. **High memory usage:**
   - Adjust Docker memory limits
   - Optimize worker concurrency
   - Enable Redis memory limits

3. **Storage issues:**
   - Monitor S3 usage
   - Implement lifecycle policies
   - Clean up old extraction jobs

### Security Checklist

- [ ] Change all default passwords
- [ ] Enable firewall (only 80, 443 open)
- [ ] Configure fail2ban for SSH
- [ ] Enable audit logging
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Implement rate limiting
- [ ] Use secret management service
- [ ] Enable database SSL
- [ ] Configure CORS properly

## Support

For issues and questions:
- GitHub Issues: https://github.com/YOUR_USERNAME/smartycrop/issues
- Documentation: https://docs.smartycrop.ai
- Email: support@smartycrop.ai