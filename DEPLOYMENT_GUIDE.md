# 🚀 SmartyCrop - Complete Deployment Guide

This guide covers all deployment options from development to production.

## 🏁 Quick Start Options

### Option 1: Lite Development (2 minutes)
```bash
make lite
# Access: http://localhost:8000
```

### Option 2: Full Development (10 minutes)
```bash
docker-compose up -d
# Frontend: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 3: Production (30 minutes)
```bash
./build-fast.sh --production
docker-compose -f docker-compose.production.yml up -d
```

## 🔧 Development Setup

### Prerequisites
- Docker & Docker Compose
- 8GB+ RAM recommended
- Ports: 3000, 8000, 5432, 6379, 5555

### Environment Configuration
Copy and configure `.env`:
```bash
# Database
DB_NAME=iconextractor
DB_USER=postgres
DB_PASSWORD=secure_password

# Security  
SECRET_KEY=your-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-key

# Optional: OAuth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Optional: Payments
STRIPE_SECRET_KEY=sk_test_your-stripe-secret
STRIPE_PUBLISHABLE_KEY=pk_test_your-stripe-key
```

### Services Included
- **PostgreSQL**: Database
- **Redis**: Cache & task queue
- **Celery**: Background workers
- **Next.js**: Frontend
- **FastAPI**: Backend API
- **Flower**: Task monitoring

## 🌐 Production Deployment

### Prerequisites
- Domain names (app.smartcrop.ai, api.smartcrop.ai)  
- SSL certificates (Let's Encrypt)
- S3-compatible storage
- 16GB+ RAM recommended

### Production Environment
```bash
# Security
ENVIRONMENT=production
SECRET_KEY=super-secure-long-random-key
DB_PASSWORD=very-secure-database-password

# Storage
STORAGE_BACKEND=s3
S3_BUCKET_NAME=your-bucket
S3_ACCESS_KEY_ID=your-key
S3_SECRET_ACCESS_KEY=your-secret

# Domains
API_BASE_URL=https://api.smartcrop.ai
FRONTEND_URL=https://app.smartcrop.ai
```

### SSL Setup
```bash
# Install Certbot
docker run -it --rm --name certbot \
  -v /etc/letsencrypt:/etc/letsencrypt \
  certbot/certbot certonly \
  --webroot -w /var/www/certbot \
  -d smartcrop.ai -d api.smartcrop.ai

# Copy certificates
cp /etc/letsencrypt/live/smartcrop.ai/* ./ssl/
```

### Deploy to Production
```bash
# Build and start
./build-fast.sh --production
docker-compose -f docker-compose.production.yml up -d

# Run migrations
docker-compose -f docker-compose.production.yml exec api alembic upgrade head

# Check status
docker-compose -f docker-compose.production.yml ps
```

## 📊 Monitoring & Maintenance

### Health Checks
```bash
# API health
curl https://api.smartcrop.ai/health

# Service status
docker-compose ps

# View logs
docker-compose logs -f api
docker-compose logs -f worker
```

### Database Backup
```bash
# Backup
docker-compose exec postgres \
  pg_dump -U postgres smartcrop > backup-$(date +%Y%m%d).sql

# Restore
docker-compose exec -T postgres \
  psql -U postgres smartcrop < backup.sql
```

### Scaling Workers
```bash
# Scale Celery workers
docker-compose up -d --scale worker=4

# Monitor with Flower
# Access: http://localhost:5555
```

## 🔒 Security Checklist

- [ ] Strong passwords for all services
- [ ] Firewall configured (only ports 80, 443)
- [ ] SSL certificates installed and auto-renewing
- [ ] Database backups scheduled
- [ ] Log monitoring configured
- [ ] Rate limiting enabled
- [ ] CORS origins restricted
- [ ] Admin users created
- [ ] API documentation disabled in production

## 🚨 Troubleshooting

### Common Issues

**API not starting:**
```bash
docker-compose logs api
# Check database connection
docker-compose exec api python -c "from app.core.database import engine; print('DB OK')"
```

**Frontend not accessible:**
```bash
docker-compose logs nginx
# Check frontend build
docker-compose exec frontend npm run build
```

**Workers not processing:**
```bash
docker-compose logs worker
# Check queue status via Flower: http://localhost:5555
```

### Performance Issues
```bash
# Check resource usage
docker stats

# Scale services
docker-compose up -d --scale worker=4

# Monitor Redis
docker-compose exec redis redis-cli info memory
```

## 📈 Optimization

### Database
```sql
-- Check slow queries
SELECT query, calls, total_time FROM pg_stat_statements;

-- Optimize tables
VACUUM ANALYZE extraction_jobs;
```

### Redis
```bash
# Set memory policy
docker-compose exec redis redis-cli config set maxmemory-policy allkeys-lru
```

## 🔄 Updates & Maintenance

### Updating the Application
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose down
./build-fast.sh --production
docker-compose -f docker-compose.production.yml up -d

# Run any new migrations
docker-compose exec api alembic upgrade head
```

### Regular Maintenance
- Weekly: Check logs for errors
- Weekly: Verify backups are working
- Monthly: Update Docker images
- Monthly: Review SSL certificate expiry
- Quarterly: Security audit and dependency updates

---

**Need help?** Check the [troubleshooting section](#troubleshooting) or review the [README.md](README.md) for more details.