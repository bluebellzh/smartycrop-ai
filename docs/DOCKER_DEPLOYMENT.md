# Docker Deployment Guide

## Overview

This guide covers deploying IconExtractor with Docker, including the automated cleanup and analytics system for optimal database performance.

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository>
cd iconExtractor
```

### 2. Start Services

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### 3. Verify Deployment

```bash
# Check cleanup system
./docker/cleanup-manager.sh status

# View logs
docker-compose logs -f api worker beat
```

## Architecture

### Services

- **postgres**: PostgreSQL 15 with analytics tables pre-installed
- **redis**: Redis for caching and Celery task queue
- **api**: FastAPI application server
- **worker**: Celery worker for background tasks
- **beat**: Celery beat scheduler for automated cleanup
- **flower**: Celery monitoring dashboard
- **frontend**: Next.js 15 frontend application (smartcrop-web)

### Database Schema v4

The database includes:
- Standard application tables (users, jobs, payments, etc.)
- **Analytics system**: `extraction_analytics` table for long-term data
- **Cleanup functions**: Automated job deletion with data preservation
- **Views**: Daily and monthly aggregated analytics

## Configuration

### Environment Variables

Key cleanup-related settings:

```bash
# Cleanup Configuration
JOB_RETENTION_DAYS=7           # Keep jobs for 7 days
CLEANUP_ENABLED=true           # Enable automated cleanup
ANALYTICS_RETENTION_DAYS=365   # Keep analytics for 1 year
```

Full configuration in `docker-compose.yml`:

```yaml
environment:
  # Database
  DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres/iconextractor
  
  # Cleanup
  JOB_RETENTION_DAYS: "7"
  CLEANUP_ENABLED: "true"
  
  # Features
  RATE_LIMIT_ENABLED: "true"
  PROMETHEUS_ENABLED: "true"
```

## Cleanup System

### Automated Schedule

The system runs automatically via Celery Beat:

- **Daily cleanup**: 3:00 AM (removes jobs older than 7 days)
- **Analytics aggregation**: Every 30 minutes
- **Weekly reports**: Mondays at 9:00 AM
- **Monthly reports**: 1st of month at 9:00 AM

### Manual Management

Use the cleanup manager script:

```bash
# Check system status
./docker/cleanup-manager.sh status

# Run manual cleanup
./docker/cleanup-manager.sh cleanup

# Dry run (preview)
./docker/cleanup-manager.sh dry-run

# Generate analytics
./docker/cleanup-manager.sh analytics week

# Check health
./docker/cleanup-manager.sh health
```

### Sample Output

```bash
$ ./docker/cleanup-manager.sh status

📊 Database Status:
  Total extraction jobs: 1,234
  Jobs > 7 days old: 0
  Jobs > 30 days old: 0
  Analytics rows: 2,456
  Analytics coverage: 90 days
  Last aggregation: 2024-01-15 14:30:00
✅ System is healthy
```

## Monitoring

### Container Health

```bash
# Check all containers
docker-compose ps

# Check specific service logs
docker-compose logs -f beat    # Scheduler logs
docker-compose logs -f worker  # Task execution logs
```

### Cleanup Logs

```bash
# View cleanup activity
./docker/cleanup-manager.sh logs

# Monitor in real-time
docker-compose logs -f beat worker | grep -i cleanup
```

### Flower Dashboard

Access Celery monitoring at http://localhost:5555

- View active tasks
- Monitor cleanup job progress
- Check task success/failure rates

### Frontend Application

Access the Next.js frontend at http://localhost:3000

- Professional marketing homepage
- Three processing modes: Icon Extraction, Portrait Background Removal, Object Segmentation
- Authentication and user dashboard
- Real-time processing status updates

## Backup and Recovery

### Database Backup

```bash
# Create backup
docker exec iconextractor-postgres-1 pg_dump -U postgres iconextractor > backup.sql

# Restore backup
docker exec -i iconextractor-postgres-1 psql -U postgres iconextractor < backup.sql
```

### Analytics Data Export

```bash
# Export analytics to CSV
./docker/cleanup-manager.sh analytics day > daily-analytics.csv
./docker/cleanup-manager.sh analytics month > monthly-analytics.csv
```

## Production Deployment

### 1. Environment Setup

Create `.env.production`:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@db-host/iconextractor

# Redis
REDIS_URL=redis://redis-host:6379/0
CELERY_BROKER_URL=redis://redis-host:6379/1

# Security
SECRET_KEY=your-production-secret-key
DEBUG=false

# Cleanup
JOB_RETENTION_DAYS=7
CLEANUP_ENABLED=true

# Storage
STORAGE_BACKEND=s3
S3_BUCKET_NAME=your-production-bucket
```

### 2. Production Compose

Use `docker-compose.production.yml`:

```bash
docker-compose -f docker-compose.production.yml up -d
```

### 3. SSL and Domain

Configure reverse proxy (nginx/traefik) for:
- SSL termination
- Domain routing
- Load balancing

### 4. Monitoring Setup

Enable monitoring stack:

```bash
# Start with monitoring
docker-compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

Includes:
- Prometheus metrics
- Grafana dashboards
- AlertManager for notifications

## Troubleshooting

### Common Issues

#### 1. Cleanup Not Running

```bash
# Check beat service
docker-compose logs beat

# Restart scheduler
docker-compose restart beat

# Manual cleanup
./docker/cleanup-manager.sh cleanup
```

#### 2. Database Connection Issues

```bash
# Check postgres health
docker-compose ps postgres

# Check connectivity
docker exec iconextractor-api-1 pg_isready -h postgres -U postgres
```

#### 3. Analytics Missing

```bash
# Check analytics tables
./docker/cleanup-manager.sh health

# Recreate if needed
docker-compose down
docker volume rm iconextractor_postgres_data
docker-compose up -d
```

#### 4. Frontend Not Accessible

```bash
# Check if frontend is running
docker-compose ps frontend

# Check logs for errors
docker-compose logs -f frontend

# Common fixes:
# 1. Kill any conflicting processes on port 3000
lsof -i :3000 | grep LISTEN
# 2. Restart frontend container
docker-compose restart frontend
# 3. Check volume mounts (should NOT include /app/.next)
docker-compose config | grep -A5 frontend
```

### Performance Issues

#### High Memory Usage

```bash
# Check container resources
docker stats

# Adjust worker concurrency
docker-compose up -d --scale worker=2
```

#### Slow Cleanup

```bash
# Check job counts
./docker/cleanup-manager.sh status

# Increase cleanup frequency or reduce retention
```

### Recovery Procedures

#### Reset Database

```bash
# Full reset (DANGER: Loses all data)
docker-compose down
docker volume rm iconextractor_postgres_data
docker-compose up -d
```

#### Migrate from v3 to v4

```bash
# Apply migration to existing database
docker exec -i iconextractor-postgres-1 psql -U postgres iconextractor < migrations/004_add_cleanup_analytics.sql

# Verify migration
./docker/cleanup-manager.sh health
```

## Scaling

### Horizontal Scaling

Scale workers based on load:

```bash
# Scale workers
docker-compose up -d --scale worker=4

# Scale with specific queues
docker-compose run worker celery -A worker.celery_app worker -Q cleanup,analytics
```

### Database Scaling

For high-volume deployments:

1. **Read Replicas**: Use read replicas for analytics queries
2. **Partitioning**: Implement table partitioning for very large datasets
3. **Archival**: Move old analytics to cheaper storage

### Storage Scaling

Configure distributed storage:

```yaml
# Use S3 for production
environment:
  STORAGE_BACKEND: s3
  S3_BUCKET_NAME: iconextractor-prod
  S3_REGION: us-east-1
```

## Best Practices

### 1. Resource Planning

- **CPU**: 2-4 cores for API, 1-2 per worker
- **Memory**: 2GB for API, 1GB per worker, 1GB for database
- **Storage**: Plan for 70% reduction after cleanup implementation

### 2. Monitoring

- Set up alerts for cleanup failures
- Monitor database size trends
- Track analytics data growth

### 3. Backup Strategy

- Daily database backups
- Weekly analytics exports
- Keep 30 days of backups

### 4. Security

- Use strong passwords
- Enable SSL in production
- Restrict database access
- Monitor for unusual activity

The cleanup system ensures your deployment remains performant and cost-effective while preserving all necessary historical data for analytics and reporting.