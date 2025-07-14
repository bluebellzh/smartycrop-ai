# Icon Extractor Web Application Architecture

## Executive Summary

The Icon Extractor is a modern, scalable web application designed to automatically extract individual icons from grid-based image layouts. Built with a microservices architecture, it provides a RESTful API for image processing, supports multiple export formats, and handles both synchronous and asynchronous workloads efficiently.

The system leverages computer vision algorithms to detect icon grids, extract individual icons with background removal, and deliver them in various formats including PNG, SVG, sprite sheets, and ZIP archives.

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
        LB[Load Balancer]
        RATE[Rate Limiter]
        AUTH[Auth Middleware]
    end
    
    subgraph "Application Layer"
        API[FastAPI Service]
        WORKER[Celery Workers]
        SCHEDULER[Beat Scheduler]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL)]
        REDIS[(Redis)]
        S3[S3 Storage]
    end
    
    subgraph "Monitoring"
        PROMETHEUS[Prometheus]
        GRAFANA[Grafana]
        LOGS[Log Aggregation]
    end
    
    WEB --> LB
    API_CLIENT --> LB
    LB --> RATE
    RATE --> AUTH
    AUTH --> API
    
    API --> POSTGRES
    API --> REDIS
    API --> S3
    
    API --> WORKER
    WORKER --> POSTGRES
    WORKER --> REDIS
    WORKER --> S3
    
    SCHEDULER --> WORKER
    
    API --> PROMETHEUS
    WORKER --> PROMETHEUS
    PROMETHEUS --> GRAFANA
    
    API --> LOGS
    WORKER --> LOGS
    
    WORKER -.-> WEBHOOK
```

### Core Architecture Principles

1. **Microservices Architecture**: Separation of concerns between API, workers, and storage
2. **Asynchronous Processing**: Long-running tasks handled by background workers
3. **Horizontal Scalability**: Stateless services that can scale independently
4. **Event-Driven Communication**: Redis pub/sub for real-time updates
5. **Cloud-Native Design**: Container-based deployment with Kubernetes orchestration

## Component Descriptions

### Frontend Layer

#### Web Application
- **Technology**: React/Next.js (planned)
- **Purpose**: Interactive UI for manual icon extraction
- **Features**:
  - Drag-and-drop image upload
  - Real-time grid detection preview
  - Manual grid adjustment tools
  - Export format selection
  - Job status monitoring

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
- **Technology**: Celery 5.3+, Redis broker
- **Purpose**: Asynchronous task processing
- **Task Types**:
  - Icon extraction processing
  - Batch job coordination
  - Webhook delivery
  - Cleanup tasks
  - Export generation

#### Core Processing Engine
- **Technology**: OpenCV, NumPy, Pillow, scikit-learn
- **Purpose**: Computer vision and image processing
- **Algorithms**:
  - Grid detection using Hough transforms
  - Background removal with GrabCut
  - Icon boundary detection
  - SVG vectorization
  - Sprite sheet generation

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

#### Redis Cache
- **Version**: 7+
- **Purpose**: Caching and message broker
- **Use Cases**:
  - API rate limiting
  - Session storage
  - Job queue management
  - Real-time notifications
  - Temporary result caching

#### S3-Compatible Object Storage
- **Options**: AWS S3, MinIO, DigitalOcean Spaces
- **Purpose**: File storage
- **Structure**:
  ```
  bucket/
  ├── uploads/
  │   └── {api_key}/{job_id}/original.{ext}
  ├── results/
  │   └── {job_id}/
  │       ├── icons/
  │       │   ├── icon_001.png
  │       │   └── icon_002.png
  │       ├── exports/
  │       │   ├── sprite_sheet.png
  │       │   └── all_icons.zip
  │       └── metadata.json
  └── temp/
  ```

## API Specifications

### Core Endpoints

#### Extraction Management
- `POST /api/v1/extractions` - Submit extraction job
- `POST /api/v1/extractions/upload` - Submit with file upload
- `GET /api/v1/extractions/{job_id}` - Get job status
- `GET /api/v1/extractions/{job_id}/results` - Get results
- `DELETE /api/v1/extractions/{job_id}` - Cancel job
- `GET /api/v1/extractions/{job_id}/download/{format}` - Download results

#### Batch Processing
- `POST /api/v1/batch` - Submit batch job
- `GET /api/v1/batch/{batch_id}` - Get batch status
- `DELETE /api/v1/batch/{batch_id}` - Cancel batch

#### Storage Management
- `POST /api/v1/storage/upload-url` - Get presigned upload URL
- `GET /api/v1/storage/download-url` - Get presigned download URL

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
    API->>API: Validate request
    API->>Queue: Queue extraction task
    API-->>User: Job ID & status
    
    Queue->>Worker: Assign task
    Worker->>Storage: Fetch image
    Worker->>Worker: Process image
    Worker->>Worker: Extract icons
    Worker->>Storage: Save results
    Worker->>API: Update job status
    
    alt Webhook configured
        Worker->>Webhook: Send completion
    end
    
    User->>API: GET /extractions/{id}
    API-->>User: Job results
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
- **Object Storage**: S3-compatible storage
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

### Object Storage: S3-Compatible
- **Justification**:
  - Industry standard API
  - Multiple provider options
  - Presigned URLs for direct access
  - Lifecycle policies
  - CDN integration

### Container Runtime: Docker + Kubernetes
- **Justification**:
  - Container portability
  - Declarative configuration
  - Self-healing capabilities
  - Service discovery
  - Resource management

## Future Enhancements

### Planned Features
1. **AI-Powered Detection**: ML models for complex layouts
2. **Real-time Processing**: WebSocket-based live updates
3. **Multi-format Input**: PDF, Sketch, Figma integration
4. **Collaborative Features**: Team workspaces
5. **Advanced Analytics**: Usage insights and optimization

### Architecture Evolution
1. **GraphQL API**: For flexible data queries
2. **Event Sourcing**: Complete audit trail
3. **Multi-Region**: Geographic distribution
4. **Edge Computing**: Processing at CDN edge
5. **Serverless Options**: Lambda/Cloud Functions for bursts