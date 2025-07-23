# Icon Extractor - Monitoring Quick Reference

## 🚀 Quick Commands

### View Logs
```bash
# All logs
docker compose logs -f

# Specific service logs
docker compose logs api --tail 100
docker compose logs worker --tail 50
docker compose logs beat --tail 20
docker compose logs flower --tail 30

# Real-time streaming
docker compose logs -f worker
docker compose logs -f api worker

# With timestamps
docker compose logs -t worker

# Last 10 minutes
docker compose logs --since 10m
```

### Monitor Tasks

#### Web Interface
- **Flower**: http://localhost:5555
  - Real-time task monitoring
  - Worker status
  - Queue inspection

#### Command Line
```bash
# Active tasks
docker compose exec worker celery -A worker.celery_app inspect active

# Task stats
docker compose exec worker celery -A worker.celery_app inspect stats

# Worker status
docker compose exec worker celery -A worker.celery_app inspect ping

# Registered tasks
docker compose exec worker celery -A worker.celery_app inspect registered
```

### Debug Issues
```bash
# Failed tasks
docker compose logs worker | grep ERROR

# Check specific task
docker compose exec redis redis-cli -n 2 GET "celery-task-meta-TASK-ID"

# Queue length
docker compose exec redis redis-cli -n 1 LLEN celery

# Monitor Redis
docker compose exec redis redis-cli monitor | grep celery
```

### Database Queries
```bash
# Recent jobs
docker compose exec api python -c "
from app.models.database import SessionLocal
from app.models.schemas import ExtractionJob
db = SessionLocal()
jobs = db.query(ExtractionJob).order_by(ExtractionJob.created_at.desc()).limit(5).all()
for job in jobs:
    print(f'{job.id}: {job.status} - {job.created_at}')
db.close()
"
```

### Service Health
```bash
# Check all services
docker compose ps

# API health
curl http://localhost:8000/health

# Database health
docker compose exec postgres pg_isready

# Redis health
docker compose exec redis redis-cli ping
```

## 🔧 Common Operations

### Restart Services
```bash
# Restart specific service
docker compose restart worker
docker compose restart beat
docker compose restart flower

# Restart all
docker compose restart
```

### Scale Workers
```bash
# Scale to 4 workers
docker compose up -d --scale worker=4
```

### Clear Queues (Caution!)
```bash
# Purge all pending tasks
docker compose exec worker celery -A worker.celery_app purge
```

## 📊 Production Commands

Replace `docker compose` with `docker-compose -f docker-compose.production.yml` for production:

```bash
# Production logs
docker-compose -f docker-compose.production.yml logs -f celery_worker

# Production task monitoring
docker-compose -f docker-compose.production.yml exec celery_worker celery -A worker.celery_app inspect active
```