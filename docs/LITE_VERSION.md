# 🌟 Icon Extractor - Lite Version Guide

## Overview

The Lite Version is designed for users who want to get started quickly without complex infrastructure setup. It provides all the core functionality of icon extraction while using minimal dependencies.

## What's Included

### ✅ Full Features
- Complete icon extraction algorithm
- Web-based user interface
- RESTful API
- Real-time processing updates
- Manual grid configuration
- Background job processing
- Multiple export formats (PNG, ZIP)

### 🚫 What's Different
- **Storage**: Local filesystem instead of S3
- **Database**: SQLite instead of PostgreSQL  
- **Queue**: Filesystem-based instead of Redis
- **Rate Limiting**: Disabled by default
- **Monitoring**: Basic logging only

## Quick Start

### 1. Using Make (Easiest)
```bash
make lite
```

### 2. Using Docker
```bash
make lite-docker
```

### 3. Manual Start
```bash
./start-lite.sh
```

## Directory Structure

```
iconExtractor/
├── storage/          # All uploaded and processed files
│   ├── uploads/      # Original uploaded images
│   ├── jobs/         # Processing job data
│   └── results/      # Extracted icons
├── data/            # SQLite database
│   └── iconextractor.db
└── logs/            # Application logs
```

## Configuration

The lite version uses these simplified settings:

```bash
# Storage
STORAGE_BACKEND=local
LOCAL_STORAGE_PATH=./storage

# Database
DATABASE_URL=sqlite+aiosqlite:///./data/iconextractor.db

# Job Queue (filesystem-based)
CELERY_BROKER_URL=filesystem://
CELERY_RESULT_BACKEND=file:///tmp/celery_results

# Features
RATE_LIMIT_ENABLED=false
PROMETHEUS_ENABLED=false
```

## Storage Management

### File Organization
```
storage/
├── uploads/
│   └── {job_id}/
│       └── original.png
└── results/
    └── {job_id}/
        ├── icons/
        │   ├── icon_01.png
        │   ├── icon_02.png
        │   └── ...
        ├── metadata.json
        └── showcase.png
```

### Disk Space
- Each extraction job typically uses 5-20MB
- Files are retained for 3 days by default
- Configure retention: `JOB_RETENTION_DAYS=7`

### Manual Cleanup
```bash
# Remove old job files
find ./storage -type f -mtime +7 -delete

# Clear all storage
make clean
```

## Performance Considerations

### Recommended Limits
- **Users**: < 100 concurrent users
- **Images**: Up to 20MB per image
- **Storage**: 10GB free disk space
- **Memory**: 2GB RAM minimum

### Optimization Tips
1. Regular cleanup of old files
2. Limit image size in frontend
3. Use manual grid specification
4. Monitor disk usage

## Upgrading to Full Version

When you need more scalability:

### 1. Export Current Data
```bash
# Create backup
tar -czf backup.tar.gz storage/ data/

# Or use migration script
python scripts/migrate_to_s3.py --source ./storage --bucket your-bucket
```

### 2. Update Configuration
```bash
# Copy full version config
cp api/.env.full api/.env

# Edit with your S3/database credentials
vim api/.env
```

### 3. Switch Backends
```bash
# Start full version
make full-docker
```

## Troubleshooting

### Common Issues

**1. Port Already in Use**
```bash
# Check what's using the ports
lsof -i :8000  # API
lsof -i :3000  # Frontend

# Kill the process or change ports
API_PORT=8001 make lite
```

**2. Permission Errors**
```bash
# Fix storage permissions
chmod -R 755 storage/
chmod -R 755 data/
```

**3. Database Locked**
```bash
# SQLite doesn't support concurrent writes
# Restart the worker if this happens
pkill -f celery
make lite
```

**4. Disk Space Full**
```bash
# Check disk usage
du -sh storage/

# Clean old files
find ./storage -type f -mtime +3 -delete
```

### Health Check
```bash
# Check if services are running
make status

# View logs
tail -f logs/api.log
tail -f logs/worker.log
```

## Security Notes

For production lite deployments:

1. **Change the secret key**:
   ```bash
   export SECRET_KEY=$(openssl rand -hex 32)
   ```

2. **Enable basic auth** for nginx:
   ```nginx
   location / {
       auth_basic "Restricted";
       auth_basic_user_file /etc/nginx/.htpasswd;
       proxy_pass http://localhost:8000;
   }
   ```

3. **Use HTTPS** with Let's Encrypt:
   ```bash
   certbot --nginx -d yourdomain.com
   ```

4. **Backup regularly**:
   ```bash
   # Daily backup cron job
   0 2 * * * tar -czf /backups/iconextractor-$(date +%Y%m%d).tar.gz /path/to/storage /path/to/data
   ```

## Monitoring

### Basic Monitoring
```bash
# Disk usage
df -h | grep -E "Filesystem|storage"

# Process status
ps aux | grep -E "uvicorn|celery"

# Recent errors
grep ERROR logs/api.log | tail -20
```

### Simple Dashboard
Create a monitoring script:
```bash
#!/bin/bash
echo "=== Icon Extractor Status ==="
echo "Disk Usage: $(du -sh storage/ | cut -f1)"
echo "Database Size: $(du -sh data/*.db | cut -f1)"
echo "Active Jobs: $(find storage/jobs -name "*.json" | wc -l)"
echo "API Status: $(curl -s http://localhost:8000/health | jq -r .status)"
```

## Conclusion

The Lite Version is perfect for:
- 🏠 Personal projects
- 🧪 Development and testing
- 🏢 Small teams (< 100 users)
- 💰 Cost-conscious deployments

When you outgrow it, upgrading to the full version is straightforward with our migration tools!