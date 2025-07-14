# Icon Extractor Deployment Guide

## Infrastructure Requirements

### Minimum Production Requirements

#### API Service (per instance)
- **CPU**: 2 vCPUs (4 vCPUs recommended)
- **Memory**: 4GB RAM (8GB recommended)
- **Storage**: 20GB SSD for application and logs
- **Network**: 1Gbps network interface
- **Instances**: Minimum 3 for high availability

#### Worker Service (per instance)
- **CPU**: 4 vCPUs (8 vCPUs for heavy workloads)
- **Memory**: 8GB RAM (16GB recommended)
- **Storage**: 50GB SSD for temporary processing
- **Network**: 1Gbps network interface
- **GPU**: Optional NVIDIA GPU for accelerated processing
- **Instances**: Minimum 3, scale based on load

#### Database Requirements
- **PostgreSQL**: Version 15+
- **CPU**: 8 vCPUs
- **Memory**: 32GB RAM
- **Storage**: 500GB SSD (with auto-scaling)
- **IOPS**: 10,000 provisioned IOPS
- **Backup**: Daily automated backups with 30-day retention

#### Redis Requirements
- **Redis**: Version 7+
- **CPU**: 4 vCPUs
- **Memory**: 16GB RAM
- **Storage**: 100GB SSD for persistence
- **Replication**: Master-slave configuration

#### Object Storage
- **S3-Compatible**: AWS S3, MinIO, or equivalent
- **Storage**: 10TB initial allocation
- **Bandwidth**: 10TB/month outbound
- **Redundancy**: Cross-region replication

### Network Architecture

```yaml
Network Topology:
  Public Subnet:
    - Load Balancer
    - NAT Gateway
    - Bastion Host
    
  Private Subnet A:
    - API Instances
    - Worker Instances
    
  Private Subnet B:
    - PostgreSQL Primary
    - Redis Master
    
  Private Subnet C:
    - PostgreSQL Replica
    - Redis Slave
```

## Kubernetes Deployment Configurations

### Namespace Configuration

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: icon-extractor
  labels:
    name: icon-extractor
    environment: production
```

### API Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: icon-extractor-api
  namespace: icon-extractor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: icon-extractor-api
  template:
    metadata:
      labels:
        app: icon-extractor-api
    spec:
      containers:
      - name: api
        image: iconextractor/api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: redis-url
        - name: S3_ACCESS_KEY_ID
          valueFrom:
            secretKeyRef:
              name: aws-secrets
              key: access-key-id
        - name: S3_SECRET_ACCESS_KEY
          valueFrom:
            secretKeyRef:
              name: aws-secrets
              key: secret-access-key
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health/ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: icon-extractor-api
  namespace: icon-extractor
spec:
  selector:
    app: icon-extractor-api
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

### Worker Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: icon-extractor-worker
  namespace: icon-extractor
spec:
  replicas: 5
  selector:
    matchLabels:
      app: icon-extractor-worker
  template:
    metadata:
      labels:
        app: icon-extractor-worker
    spec:
      containers:
      - name: worker
        image: iconextractor/worker:latest
        command: ["celery", "-A", "app.worker", "worker", "--loglevel=info"]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: redis-url
        - name: CELERY_BROKER_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: celery-broker-url
        resources:
          requests:
            memory: "8Gi"
            cpu: "4"
          limits:
            memory: "16Gi"
            cpu: "8"
        volumeMounts:
        - name: temp-storage
          mountPath: /tmp/processing
      volumes:
      - name: temp-storage
        emptyDir:
          sizeLimit: 50Gi
```

### Scheduler Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: icon-extractor-scheduler
  namespace: icon-extractor
spec:
  replicas: 1
  selector:
    matchLabels:
      app: icon-extractor-scheduler
  template:
    metadata:
      labels:
        app: icon-extractor-scheduler
    spec:
      containers:
      - name: scheduler
        image: iconextractor/worker:latest
        command: ["celery", "-A", "app.worker", "beat", "--loglevel=info"]
        env:
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: redis-url
        - name: CELERY_BROKER_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: celery-broker-url
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1"
```

### Ingress Configuration

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: icon-extractor-ingress
  namespace: icon-extractor
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/proxy-body-size: "50m"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - api.iconextractor.com
    secretName: icon-extractor-tls
  rules:
  - host: api.iconextractor.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: icon-extractor-api
            port:
              number: 80
```

### Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: icon-extractor-api-hpa
  namespace: icon-extractor
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: icon-extractor-api
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: icon-extractor-worker-hpa
  namespace: icon-extractor
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: icon-extractor-worker
  minReplicas: 5
  maxReplicas: 50
  metrics:
  - type: Pods
    pods:
      metric:
        name: celery_queue_length
      target:
        type: AverageValue
        averageValue: "30"
```

## Environment Variables

### API Service Environment

```bash
# Application Settings
APP_NAME=Icon Extractor API
APP_VERSION=1.0.0
DEBUG=false
LOG_LEVEL=INFO

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=4
API_V1_PREFIX=/api/v1

# Database Configuration
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/iconextractor
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40

# Redis Configuration
REDIS_URL=redis://:password@redis:6379/0
REDIS_POOL_SIZE=10

# Celery Configuration
CELERY_BROKER_URL=redis://:password@redis:6379/1
CELERY_RESULT_BACKEND=redis://:password@redis:6379/2
CELERY_TASK_TIME_LIMIT=300
CELERY_TASK_SOFT_TIME_LIMIT=240

# Storage Configuration
STORAGE_BACKEND=s3
S3_ENDPOINT_URL=https://s3.amazonaws.com
S3_ACCESS_KEY_ID=your-access-key
S3_SECRET_ACCESS_KEY=your-secret-key
S3_BUCKET_NAME=icon-extractor-prod
S3_REGION=us-east-1

# Security
SECRET_KEY=your-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_DEFAULT=100
RATE_LIMIT_BURST=20

# Features
ENABLE_WEBHOOKS=true
ENABLE_BATCH_PROCESSING=true
PROMETHEUS_ENABLED=true
```

### Worker Service Environment

```bash
# Worker Specific
WORKER_CONCURRENCY=4
WORKER_PREFETCH_MULTIPLIER=1
WORKER_MAX_TASKS_PER_CHILD=1000
WORKER_TASK_SOFT_TIME_LIMIT=240
WORKER_TASK_TIME_LIMIT=300

# Processing Configuration
MAX_IMAGE_SIZE_MB=50
MAX_GRID_SIZE=20
PROCESSING_TIMEOUT=300

# Temporary Storage
TEMP_STORAGE_PATH=/tmp/processing
CLEANUP_INTERVAL=3600
```

## Monitoring Setup

### Prometheus Configuration

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
  namespace: monitoring
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
      evaluation_interval: 15s
    
    scrape_configs:
    - job_name: 'icon-extractor-api'
      kubernetes_sd_configs:
      - role: pod
        namespaces:
          names:
          - icon-extractor
      relabel_configs:
      - source_labels: [__meta_kubernetes_pod_label_app]
        action: keep
        regex: icon-extractor-api
      - source_labels: [__meta_kubernetes_pod_name]
        target_label: instance
      - target_label: __address__
        replacement: localhost:9090
    
    - job_name: 'icon-extractor-worker'
      kubernetes_sd_configs:
      - role: pod
        namespaces:
          names:
          - icon-extractor
      relabel_configs:
      - source_labels: [__meta_kubernetes_pod_label_app]
        action: keep
        regex: icon-extractor-worker
```

### Grafana Dashboards

```json
{
  "dashboard": {
    "title": "Icon Extractor Monitoring",
    "panels": [
      {
        "title": "API Request Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total{job=\"icon-extractor-api\"}[5m])"
          }
        ]
      },
      {
        "title": "Job Processing Rate",
        "targets": [
          {
            "expr": "rate(celery_tasks_total{job=\"icon-extractor-worker\"}[5m])"
          }
        ]
      },
      {
        "title": "Queue Length",
        "targets": [
          {
            "expr": "celery_queue_length{queue=\"icon_extraction\"}"
          }
        ]
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])"
          }
        ]
      }
    ]
  }
}
```

### Logging Configuration

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluent-bit-config
  namespace: logging
data:
  fluent-bit.conf: |
    [SERVICE]
        Flush         5
        Log_Level     info
        Daemon        off
    
    [INPUT]
        Name              tail
        Path              /var/log/containers/*icon-extractor*.log
        Parser            docker
        Tag               icon-extractor.*
        Refresh_Interval  5
    
    [FILTER]
        Name         parser
        Match        icon-extractor.*
        Key_Name     log
        Parser       json
        Reserve_Data True
    
    [OUTPUT]
        Name         es
        Match        icon-extractor.*
        Host         elasticsearch
        Port         9200
        Index        icon-extractor
        Type         _doc
```

## CI/CD Pipeline

### GitHub Actions Workflow

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
    tags: ['v*']

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: Run tests
      run: |
        pytest tests/ --cov=app --cov-report=xml
    
    - name: Run linters
      run: |
        black --check .
        ruff check .
        mypy app/

  build:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Log in to Container Registry
      uses: docker/login-action@v2
      with:
        registry: ${{ env.REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Build and push API image
      uses: docker/build-push-action@v4
      with:
        context: .
        file: ./Dockerfile.api
        push: true
        tags: |
          ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/api:latest
          ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/api:${{ github.sha }}
    
    - name: Build and push Worker image
      uses: docker/build-push-action@v4
      with:
        context: .
        file: ./Dockerfile.worker
        push: true
        tags: |
          ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/worker:latest
          ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/worker:${{ github.sha }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Configure kubectl
      uses: azure/setup-kubectl@v3
      with:
        version: 'latest'
    
    - name: Set up Kustomize
      run: |
        curl -s "https://raw.githubusercontent.com/kubernetes-sigs/kustomize/master/hack/install_kustomize.sh" | bash
        sudo mv kustomize /usr/local/bin/
    
    - name: Deploy to Kubernetes
      env:
        KUBE_CONFIG: ${{ secrets.KUBE_CONFIG }}
      run: |
        echo "$KUBE_CONFIG" | base64 -d > kubeconfig
        export KUBECONFIG=kubeconfig
        
        cd k8s/overlays/production
        kustomize edit set image \
          api=${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/api:${{ github.sha }} \
          worker=${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/worker:${{ github.sha }}
        
        kustomize build . | kubectl apply -f -
        kubectl rollout status deployment/icon-extractor-api -n icon-extractor
        kubectl rollout status deployment/icon-extractor-worker -n icon-extractor
```

### Dockerfile.api

```dockerfile
FROM python:3.11-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq5 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY api/ ./api/
COPY shared/ ./shared/

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "api.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Dockerfile.worker

```dockerfile
FROM python:3.11-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies including OpenCV requirements
RUN apt-get update && apt-get install -y \
    libpq5 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY worker/ ./worker/
COPY shared/ ./shared/

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Create temp directory for processing
RUN mkdir -p /tmp/processing

CMD ["celery", "-A", "worker.app", "worker", "--loglevel=info"]
```

## Deployment Checklist

### Pre-deployment
- [ ] All tests passing in CI/CD pipeline
- [ ] Security scan completed on container images
- [ ] Database migrations tested and ready
- [ ] Backup procedures verified
- [ ] Rollback plan documented
- [ ] Load testing completed

### Deployment Steps
1. [ ] Update configuration secrets in Kubernetes
2. [ ] Deploy database migrations
3. [ ] Deploy new application version (canary/blue-green)
4. [ ] Verify health checks passing
5. [ ] Run smoke tests
6. [ ] Monitor error rates and performance
7. [ ] Complete rollout or rollback

### Post-deployment
- [ ] Verify all services healthy
- [ ] Check monitoring dashboards
- [ ] Review error logs
- [ ] Update documentation
- [ ] Notify stakeholders
- [ ] Schedule post-mortem if issues occurred

## Disaster Recovery

### Backup Strategy
- **Database**: Daily automated backups with 30-day retention
- **Object Storage**: Cross-region replication
- **Configuration**: Version controlled in Git
- **Secrets**: Backed up in secure vault

### Recovery Procedures
1. **Database Recovery**: Restore from point-in-time backup
2. **Application Recovery**: Redeploy from container registry
3. **Data Recovery**: Restore from S3 versioning
4. **Configuration Recovery**: Apply from Git repository

### RTO/RPO Targets
- **Recovery Time Objective (RTO)**: 1 hour
- **Recovery Point Objective (RPO)**: 15 minutes for database, 1 hour for files