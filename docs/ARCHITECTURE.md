# Icon Extractor Pro - System Architecture

## Executive Summary

Icon Extractor Pro is a modern, production-ready web application designed for comprehensive image processing tasks with three core processing modes: icon extraction, portrait removal, and object segmentation. Built with a microservices architecture, it provides a RESTful API for image processing, supports multiple export formats, and handles both synchronous and asynchronous workloads efficiently.

The system leverages computer vision algorithms and AI models to detect icon grids, remove backgrounds from portraits and objects, and segment complex images. Background replacement is now implemented as a two-phase process (remove then apply) rather than a separate mode, providing more flexibility and efficiency. Results are delivered in various formats including PNG, WebP, sprite sheets, and ZIP archives.

**Key Production Features:**
- Local filesystem storage with automatic file cleanup
- Redis-based message queue for reliable job processing
- Celery workers for distributed task execution
- Automatic file retention policies (uploads: 30 minutes, results: 1 day)

## System Overview

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Application]
        API_CLIENT[API Clients]
        WEBHOOK[Webhook Receivers]
    end
    
    subgraph "API Gateway"
        LB[Load Balancer/Nginx]
        RATE[Rate Limiter]
        AUTH[Auth Middleware]
    end
    
    subgraph "Application Layer"
        API[FastAPI Service]
        WORKER[Celery Workers]
        SCHEDULER[Celery Beat]
        CLEANUP[Cleanup Tasks]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL)]
        REDIS[(Redis)]
        LOCAL[Local Storage]
    end
    
    subgraph "File Management"
        UPLOADS[/storage/uploads/]
        RESULTS[/storage/results/]
        TEMP[/storage/temp/]
    end
    
    subgraph "Monitoring"
        LOGS[Application Logs]
        METRICS[System Metrics]
    end
    
    WEB --> LB
    API_CLIENT --> LB
    LB --> RATE
    RATE --> AUTH
    AUTH --> API
    
    API --> POSTGRES
    API --> REDIS
    API --> LOCAL
    
    API --> WORKER
    WORKER --> POSTGRES
    WORKER --> REDIS
    WORKER --> LOCAL
    
    SCHEDULER --> WORKER
    SCHEDULER --> CLEANUP
    
    LOCAL --> UPLOADS
    LOCAL --> RESULTS
    LOCAL --> TEMP
    
    CLEANUP --> UPLOADS
    CLEANUP --> RESULTS
    CLEANUP --> TEMP
    
    API --> LOGS
    WORKER --> LOGS
    CLEANUP --> LOGS
    
    WORKER -.-> WEBHOOK
```

### Core Architecture Principles

1. **Microservices Architecture**: Separation of concerns between API, workers, and storage
2. **Asynchronous Processing**: Long-running tasks handled by Celery workers with Redis
3. **Horizontal Scalability**: Stateless services that can scale independently
4. **Event-Driven Communication**: Redis pub/sub for real-time updates
5. **Local Storage**: High-performance local filesystem storage with automatic cleanup
6. **Container-Ready**: Docker-based deployment with production optimizations
7. **File Lifecycle Management**: Automatic cleanup based on configurable retention policies

## Component Descriptions

### Frontend Layer

#### Web Application
- **Technology**: Next.js 15 with React 19, TypeScript, Tailwind CSS v4
- **Purpose**: Interactive UI for comprehensive image processing
- **Features**:
  - Drag-and-drop image upload
  - Three processing modes (icon extraction, portrait removal, object segmentation)
  - Real-time job status monitoring (WebSocket optional)
  - Two-phase background processing (remove → apply)
  - Multiple export formats (PNG, WebP, ZIP)
  - API key authentication
  - Batch processing support
  - Mobile-responsive interface

#### API Clients
- **Technology**: Various SDKs (Python, JavaScript, etc.)
- **Purpose**: Programmatic access to the extraction service
- **Features**:
  - Async/await patterns
  - Automatic retry logic
  - Webhook integration
  - Batch processing support

### Backend Services

#### FastAPI Application
- **Technology**: Python 3.11+, FastAPI, Uvicorn
- **Purpose**: RESTful API service
- **Key Features**:
  - OpenAPI documentation
  - Request validation with Pydantic
  - JWT-based authentication
  - Rate limiting
  - CORS support
  - Prometheus metrics

#### Celery Workers
- **Technology**: Celery 5.3+, Redis broker and result backend
- **Purpose**: Asynchronous task processing and file lifecycle management
- **Worker Types**:
  - **Processing Workers**: Image processing tasks (icon, portrait, object, background)
  - **Cleanup Workers**: File retention and cleanup tasks
  - **Webhook Workers**: Notification delivery
- **Task Types**:
  - Icon extraction processing
  - AI-powered background removal
  - Portrait and object segmentation
  - Background replacement
  - Batch job coordination
  - File cleanup and retention
  - Webhook delivery
  - Export generation

#### Celery Beat Scheduler
- **Technology**: Celery Beat with Redis persistence
- **Purpose**: Scheduled task execution
- **Scheduled Tasks**:
  - File cleanup every 5 minutes
  - Database maintenance every hour
  - System health checks every 15 minutes
  - Usage statistics aggregation daily

#### Core Processing Engine
- **Technology**: OpenCV, NumPy, Pillow, scikit-learn, TensorFlow.js
- **Purpose**: Computer vision and AI-powered image processing
- **Algorithms**:
  - Grid detection using Hough transforms
  - Background removal with GrabCut and U²-Net
  - Portrait segmentation with ModNet
  - Object detection and segmentation
  - Icon boundary detection
  - SVG vectorization
  - Sprite sheet generation
- **Processing Modes**:
  - **Icon Extraction**: Extract icons from grid layouts and sprite sheets
  - **Portrait Removal**: AI-powered background removal from portraits
  - **Object Segmentation**: Extract and segment objects from complex backgrounds
- **Background Processing** (Two-phase approach):
  - **Phase 1**: Background removal (`/remove-background`)
  - **Phase 2**: Background application (`/apply-background`)

### Data Storage

#### PostgreSQL Database
- **Version**: 15+
- **Purpose**: Primary data store
- **Schema**:
  - Users and API keys
  - Job metadata and status
  - Usage statistics
  - Audit logs
- **Features**:
  - Connection pooling with asyncpg
  - Row-level security
  - Automated backups

#### Redis Message Broker & Cache
- **Version**: 7+
- **Purpose**: Message broker, result backend, and caching
- **Configuration**:
  - **Memory Policy**: `allkeys-lru` for cache eviction
  - **Persistence**: RDB snapshots + AOF for durability
  - **Max Memory**: 2GB with eviction policy
- **Use Cases**:
  - **Message Broker**: Celery task queue (priority queues)
  - **Result Backend**: Task results and status
  - **Cache**: API rate limiting, session storage
  - **Pub/Sub**: Real-time WebSocket notifications
  - **Job State**: Processing status and progress tracking

#### Local File Storage
- **Technology**: High-performance local filesystem storage
- **Purpose**: Temporary file storage with automatic cleanup
- **Structure**:
  ```
  /storage/
  ├── uploads/          # Original uploaded files (30 min retention)
  │   └── {job_id}/
  │       ├── original.{ext}
  │       └── converted.png     # Format conversion if needed
  ├── results/          # Processed results (1 day retention)
  │   └── {job_id}/
  │       ├── icons/
  │       │   ├── icon_001.png
  │       │   └── icon_002.png
  │       ├── processed/
  │       │   └── output.png    # AI processed results
  │       ├── exports/
  │       │   ├── sprite_sheet.png
  │       │   └── all_icons.zip
  │       └── metadata.json
  ├── temp/             # Temporary processing files (immediate cleanup)
  │   └── {job_id}/
  └── logs/             # Processing logs (7 days retention)
      └── {date}/
  ```
- **File Lifecycle**:
  - **Uploads**: Deleted after 30 minutes (configurable)
  - **Results**: Deleted after 1 day (configurable)
  - **Temp files**: Deleted immediately after processing (configurable)
  - **Logs**: Rotated and compressed after 7 days
- **Cleanup Strategy**:
  - Scheduled cleanup every 1 hour via Celery Beat (configurable, starts at 1 hour for low traffic)
  - Disk space monitoring every 30 minutes (configurable)
  - Graceful handling of active processing jobs
  - Emergency cleanup when disk usage > 90%
  - All intervals adjustable via environment variables

## API Specifications

### Core Endpoints

#### Extraction Management
- `POST /api/v1/extractions` - Submit extraction job (multipart form data)
- `GET /api/v1/extractions/{job_id}` - Get job status
- `GET /api/v1/extractions/{job_id}/results` - Get job results
- `DELETE /api/v1/extractions/{job_id}` - Cancel job
- `GET /api/v1/extractions/{job_id}/download/{format}` - Download results

#### Background Processing
- `POST /api/v1/extractions/remove-background` - Remove background (Phase 1)
- `POST /api/v1/extractions/apply-background` - Apply new background (Phase 2)

#### Extraction Parameters
- `file`: Image file (multipart upload)
- `mode`: `icon` | `portrait` | `object`
- `grid_rows`: Number of rows (for icon mode)
- `grid_cols`: Number of columns (for icon mode)
- `custom_grid_lines`: Custom grid positions (JSON)
- `export_formats`: Comma-separated formats
- `webhook_url`: Optional webhook for completion

#### Background Parameters
- `background_type`: `COLOR` | `GRADIENT` | `PATTERN` | `IMAGE`
- `color`: Hex color for solid backgrounds
- `gradient_start` / `gradient_end`: Hex colors for gradient start/end
- `gradient_direction`: `vertical` | `horizontal` | `diagonal` (for gradients)
- `pattern_type`: `stripes` | `dots` | `grid` (for pattern backgrounds)
- `pattern_color`: Hex color for patterns
- `pattern_size`: Size in pixels for pattern elements
- `image_url`: For image backgrounds

#### Batch Processing
- `POST /api/v1/batch` - Submit batch job
- `GET /api/v1/batch/{batch_id}` - Get batch status
- `DELETE /api/v1/batch/{batch_id}` - Cancel batch

#### File Management
- `GET /api/v1/files/{job_id}/download/{filename}` - Download processed files
- `DELETE /api/v1/files/{job_id}` - Manual cleanup (admin only)
- `GET /api/v1/storage/stats` - Storage usage statistics
- `POST /api/v1/storage/cleanup` - Force cleanup (admin only)

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Auth
    participant DB
    
    Client->>API: Request with API Key
    API->>Auth: Validate API Key
    Auth->>DB: Check key validity
    DB-->>Auth: Key details
    Auth-->>API: Authentication result
    
    alt Valid Key
        API->>API: Process request
        API-->>Client: Success response
    else Invalid Key
        API-->>Client: 401 Unauthorized
    end
```

## Data Flow

### Icon Extraction Process

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Queue
    participant Worker
    participant Storage
    participant Webhook
    
    User->>API: POST /extractions
    API->>API: Validate request & save file
    API->>Queue: Queue processing task
    API-->>User: Job ID & status
    
    Queue->>Worker: Assign task
    Worker->>Storage: Read uploaded image
    Worker->>Worker: Process image (AI/Grid)
    Worker->>Storage: Save results
    Worker->>API: Update job status
    
    alt Webhook configured
        Worker->>Webhook: Send completion
    end
    
    Note over Storage: Files auto-deleted after retention period
    
    User->>API: GET /extractions/{id}
    API-->>User: Job results (if not expired)
```

### Batch Processing Flow

```mermaid
graph LR
    A[Batch Request] --> B[Create Parent Job]
    B --> C{Split into Tasks}
    C --> D1[Job 1]
    C --> D2[Job 2]
    C --> D3[Job N]
    
    D1 --> E[Process]
    D2 --> E
    D3 --> E
    
    E --> F{All Complete?}
    F -->|Yes| G[Aggregate Results]
    F -->|No| E
    
    G --> H[Send Notification]
```

## Deployment Architecture

### Container Architecture

```yaml
services:
  api:
    image: iconextractor/api:latest
    replicas: 3
    resources:
      requests:
        cpu: 500m
        memory: 1Gi
      limits:
        cpu: 2000m
        memory: 2Gi
    
  worker:
    image: iconextractor/worker:latest
    replicas: 5
    resources:
      requests:
        cpu: 1000m
        memory: 2Gi
      limits:
        cpu: 4000m
        memory: 4Gi
    
  scheduler:
    image: iconextractor/scheduler:latest
    replicas: 1
    
  nginx:
    image: nginx:alpine
    replicas: 2
```

### Infrastructure Components

- **Kubernetes Cluster**: Container orchestration
- **Ingress Controller**: NGINX for load balancing
- **Service Mesh**: Istio for service communication
- **Message Queue**: Redis with persistence
- **Database**: PostgreSQL with read replicas
- **Local Storage**: High-performance SSD storage with monitoring
- **CDN**: CloudFront/Cloudflare for static assets

## Security Considerations

### Authentication & Authorization
- **API Key Management**: Secure generation and rotation
- **Rate Limiting**: Per-key and global limits
- **JWT Tokens**: Short-lived session tokens
- **Role-Based Access**: Admin, user, and service roles

### Data Security
- **Encryption at Rest**: All storage encrypted
- **Encryption in Transit**: TLS 1.3 for all communications
- **Input Validation**: Strict schema validation
- **File Type Validation**: Magic number verification
- **Size Limits**: Configurable per-tier limits

### Infrastructure Security
- **Network Policies**: Kubernetes network segmentation
- **Secret Management**: HashiCorp Vault integration
- **Image Scanning**: Container vulnerability scanning
- **RBAC**: Kubernetes role-based access
- **Audit Logging**: Comprehensive activity logs

## Scalability Approach

### Horizontal Scaling

#### API Service
- **Auto-scaling**: Based on CPU and request rate
- **Load Balancing**: Round-robin with health checks
- **Connection Pooling**: Database and Redis pools
- **Caching Strategy**: Multi-level caching

#### Worker Scaling
- **Queue-based**: Scale based on queue depth
- **Priority Queues**: Separate queues by job size
- **Resource Limits**: Prevent resource exhaustion
- **Graceful Shutdown**: Complete tasks before termination

### Performance Optimization

#### Caching Layers
1. **CDN Cache**: Static assets and results
2. **Redis Cache**: Hot data and sessions
3. **Application Cache**: In-memory LRU cache
4. **Database Cache**: Query result caching

#### Database Optimization
- **Read Replicas**: Distribute read load
- **Connection Pooling**: Reduce connection overhead
- **Query Optimization**: Indexed lookups
- **Partitioning**: Time-based partitioning for jobs

## Technology Choices and Justifications

### Backend Framework: FastAPI
- **Justification**:
  - Native async/await support
  - Automatic OpenAPI documentation
  - High performance (Starlette + Pydantic)
  - Type hints and validation
  - Modern Python features

### Task Queue: Celery + Redis
- **Justification**:
  - Mature and battle-tested
  - Distributed task execution
  - Result backend support
  - Scheduled tasks (Celery Beat)
  - Monitoring tools (Flower)

### Image Processing: OpenCV + Pillow
- **Justification**:
  - OpenCV: Advanced computer vision algorithms
  - Pillow: Efficient image manipulation
  - NumPy: Fast array operations
  - scikit-learn: ML-based detection

### Database: PostgreSQL
- **Justification**:
  - ACID compliance
  - JSON support for metadata
  - Full-text search capabilities
  - Robust replication
  - Extensions (PostGIS for future features)

### Local File Storage: Filesystem
- **Justification**:
  - High-performance local access
  - No network latency for file operations
  - Simplified deployment and dependencies
  - Automatic cleanup with Celery Beat
  - Cost-effective for temporary files

### Container Runtime: Docker + Kubernetes
- **Justification**:
  - Container portability
  - Declarative configuration
  - Self-healing capabilities
  - Service discovery
  - Resource management

## File Cleanup Implementation

### Celery Beat Configuration

```python
# celery_config.py
import os
from celery.schedules import crontab

# Configurable cleanup intervals
CLEANUP_INTERVAL_MINUTES = int(os.getenv('CLEANUP_INTERVAL_MINUTES', '60'))  # Default: 1 hour
DISK_CHECK_INTERVAL_MINUTES = int(os.getenv('DISK_CHECK_INTERVAL_MINUTES', '30'))  # Default: 30 minutes

beat_schedule = {
    'cleanup-expired-files': {
        'task': 'tasks.cleanup_expired_files',
        'schedule': crontab(minute=f'*/{CLEANUP_INTERVAL_MINUTES}'),  # Configurable interval
    },
    'disk-space-check': {
        'task': 'tasks.check_disk_space',
        'schedule': crontab(minute=f'*/{DISK_CHECK_INTERVAL_MINUTES}'),  # Configurable interval
    },
    'database-maintenance': {
        'task': 'tasks.database_maintenance',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
}
```

### Cleanup Tasks Implementation

```python
# tasks/cleanup.py
import os
import time
import shutil
from pathlib import Path
from celery import shared_task
from datetime import datetime, timedelta

@shared_task
def cleanup_expired_files():
    """Remove expired files based on retention policies"""
    import os
    
    storage_path = Path(os.getenv('STORAGE_PATH', '/storage'))
    
    # Configurable retention periods
    upload_retention_minutes = int(os.getenv('FILE_RETENTION_UPLOADS', '30'))
    result_retention_hours = int(os.getenv('FILE_RETENTION_RESULTS', '24'))
    temp_retention_minutes = int(os.getenv('FILE_RETENTION_TEMP', '0'))
    
    # Clean uploads (default: 30 minutes retention)
    uploads_path = storage_path / 'uploads'
    cleanup_directory(uploads_path, minutes=upload_retention_minutes)
    
    # Clean results (default: 24 hours retention)
    results_path = storage_path / 'results'
    cleanup_directory(results_path, hours=result_retention_hours)
    
    # Clean temp files (default: immediate cleanup)
    temp_path = storage_path / 'temp'
    cleanup_directory(temp_path, minutes=temp_retention_minutes)

def cleanup_directory(path: Path, days=0, hours=0, minutes=0):
    """Remove files older than specified time"""
    if not path.exists():
        return
    
    cutoff_time = datetime.now() - timedelta(days=days, hours=hours, minutes=minutes)
    removed_count = 0
    freed_bytes = 0
    
    for item in path.iterdir():
        if item.is_dir():
            # Check directory modification time
            mtime = datetime.fromtimestamp(item.stat().st_mtime)
            if mtime < cutoff_time:
                size = get_directory_size(item)
                shutil.rmtree(item)
                removed_count += 1
                freed_bytes += size
        else:
            # Check file modification time
            mtime = datetime.fromtimestamp(item.stat().st_mtime)
            if mtime < cutoff_time:
                size = item.stat().st_size
                item.unlink()
                removed_count += 1
                freed_bytes += size
    
    if removed_count > 0:
        logger.info(f"Cleaned {removed_count} items from {path}, freed {freed_bytes/1024/1024:.1f}MB")

@shared_task
def check_disk_space():
    """Monitor disk usage and trigger emergency cleanup if needed"""
    storage_path = Path('/storage')
    usage = shutil.disk_usage(storage_path)
    
    usage_percent = (usage.used / usage.total) * 100
    
    if usage_percent > 90:
        logger.warning(f"Disk usage critical: {usage_percent:.1f}%")
        emergency_cleanup()
    elif usage_percent > 80:
        logger.warning(f"Disk usage high: {usage_percent:.1f}%")
    
    return {
        'total_gb': usage.total / (1024**3),
        'used_gb': usage.used / (1024**3),
        'free_gb': usage.free / (1024**3),
        'usage_percent': usage_percent
    }

def emergency_cleanup():
    """Aggressive cleanup when disk space is critical"""
    storage_path = Path('/storage')
    
    # Reduce retention times for emergency
    cleanup_directory(storage_path / 'uploads', minutes=10)  # 10 min instead of 30
    cleanup_directory(storage_path / 'results', hours=12)    # 12 hours instead of 1 day
    cleanup_directory(storage_path / 'temp', minutes=0)      # Immediate
    cleanup_directory(storage_path / 'logs', days=1)         # 1 day instead of 7

def get_directory_size(path: Path) -> int:
    """Calculate total size of directory"""
    total = 0
    for item in path.rglob('*'):
        if item.is_file():
            total += item.stat().st_size
    return total
```

### Deployment Updates

#### Production Docker Compose

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  api:
    build: .
    volumes:
      - ./storage:/storage
      - ./logs:/app/logs
    environment:
      - STORAGE_PATH=/storage
      # File retention periods (configurable)
      - FILE_RETENTION_UPLOADS=30      # minutes (30 min default)
      - FILE_RETENTION_RESULTS=24      # hours (1 day default)
      - FILE_RETENTION_TEMP=0          # minutes (immediate cleanup)
      # Cleanup intervals (configurable)
      - CLEANUP_INTERVAL_MINUTES=60    # 1 hour cleanup (for low traffic)
      - DISK_CHECK_INTERVAL_MINUTES=30 # 30 min disk checks
    
  worker:
    build: .
    command: celery -A app.celery worker --loglevel=info
    volumes:
      - ./storage:/storage
      - ./logs:/app/logs
    environment:
      - STORAGE_PATH=/storage
      - FILE_RETENTION_UPLOADS=30
      - FILE_RETENTION_RESULTS=24
      - FILE_RETENTION_TEMP=0
    
  scheduler:
    build: .
    command: celery -A app.celery beat --loglevel=info
    volumes:
      - ./storage:/storage
      - ./logs:/app/logs
    environment:
      - STORAGE_PATH=/storage
      - FILE_RETENTION_UPLOADS=30
      - FILE_RETENTION_RESULTS=24
      - FILE_RETENTION_TEMP=0
      - CLEANUP_INTERVAL_MINUTES=60    # Initial setting: 1 hour
      - DISK_CHECK_INTERVAL_MINUTES=30
    
  redis:
    image: redis:7-alpine
    command: redis-server --maxmemory 2gb --maxmemory-policy allkeys-lru
    volumes:
      - redis_data:/data
    
  postgres:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: iconextractor
      POSTGRES_USER: iconextractor
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}

volumes:
  redis_data:
  postgres_data:
```

#### Monitoring and Alerting

```python
# monitoring/disk_monitor.py
import psutil
import logging
from prometheus_client import Gauge

disk_usage_gauge = Gauge('disk_usage_percent', 'Disk usage percentage')
files_processed_gauge = Gauge('files_processed_total', 'Total files processed')
cleanup_runs_gauge = Gauge('cleanup_runs_total', 'Total cleanup runs')

def update_metrics():
    """Update monitoring metrics"""
    usage = psutil.disk_usage('/storage')
    usage_percent = (usage.used / usage.total) * 100
    disk_usage_gauge.set(usage_percent)
    
    # Alert if usage > 85%
    if usage_percent > 85:
        send_alert(f"High disk usage: {usage_percent:.1f}%")
```

## Future Enhancements

### Current Features
1. **Three Processing Modes**: 
   - Icon extraction from grids and sprite sheets
   - Portrait removal with AI-powered segmentation
   - Object segmentation from complex backgrounds
2. **Two-Phase Background System**: 
   - Separate removal and application endpoints
   - Reusable background-removed results
   - Multiple background types supported
3. **Production Architecture**:
   - PostgreSQL for metadata
   - Redis for task queue and caching
   - Celery for distributed processing
   - Local storage with automatic cleanup
4. **API Features**:
   - RESTful API with OpenAPI documentation
   - API key authentication
   - Multipart form data support
   - WebSocket support (optional)
5. **File Management**: 
   - Automatic retention policies
   - Scheduled cleanup tasks
   - Configurable retention periods

### Planned Features
1. **Advanced AI Models**: Enhanced segmentation accuracy
2. **Multi-format Input**: PDF, Sketch, Figma integration
3. **Collaborative Features**: Team workspaces
4. **Advanced Analytics**: Usage insights and optimization
5. **Edge Refinement**: Manual touch-up tools
6. **Cloud Storage Option**: S3 integration for large deployments

### Architecture Evolution
1. **GraphQL API**: For flexible data queries
2. **Event Sourcing**: Complete audit trail
3. **Multi-Region**: Geographic distribution
4. **Edge Computing**: Processing at CDN edge
5. **Serverless Options**: Lambda/Cloud Functions for bursts
6. **Hybrid Storage**: Local + cloud storage strategies