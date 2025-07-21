# Production Monitoring Setup

This document describes the monitoring infrastructure for Icon Extractor Pro in production.

## Overview

The monitoring stack consists of:
- **Prometheus**: Metrics collection and storage
- **Grafana**: Visualization and dashboards
- **Alertmanager**: Alert routing and notifications
- **Node Exporter**: System metrics
- **Redis Exporter**: Redis metrics
- **PostgreSQL Exporter**: Database metrics

## Metrics Collected

### Application Metrics

#### HTTP Metrics
- `http_requests_total`: Total HTTP requests by method, endpoint, and status
- `http_request_duration_seconds`: Request latency histogram

#### Job Processing Metrics
- `jobs_created_total`: Total jobs created by mode
- `jobs_completed_total`: Total jobs completed by mode and status
- `job_processing_duration_seconds`: Job processing time histogram
- `active_jobs`: Currently active jobs gauge

#### AI Model Metrics
- `ai_model_loaded`: Whether AI models are loaded
- `ai_model_inference_duration_seconds`: Model inference time
- `ai_model_errors_total`: AI model errors by type

#### File Processing Metrics
- `files_processed_total`: Total files processed
- `file_size_bytes`: Size distribution of processed files
- `background_removal_total`: Background removal operations
- `background_replacement_total`: Background replacement operations

#### Storage Metrics
- `temp_storage_usage_bytes`: Temporary storage usage
- `temp_files_count`: Number of temporary files
- `cleanup_operations_total`: Cleanup operations performed

#### Cache Metrics
- `cache_hits_total`: Cache hits by type
- `cache_misses_total`: Cache misses by type
- `cache_evictions_total`: Cache evictions

#### API Key Metrics
- `api_key_requests_total`: Requests by API key
- `api_key_rate_limit_exceeded_total`: Rate limit exceeded events

### System Metrics (via exporters)
- CPU usage
- Memory usage
- Disk usage
- Network I/O
- Database connections
- Redis memory usage

## Setup Instructions

### 1. Start Monitoring Stack

```bash
# Create network if not exists
docker network create iconextractor_network

# Start monitoring services
docker-compose -f docker-compose.monitoring.yml up -d
```

### 2. Configure Production Application

Ensure these environment variables are set:

```bash
# Enable Prometheus metrics
PROMETHEUS_ENABLED=true

# Enable authentication for monitoring endpoints
REQUIRE_AUTH=true
```

### 3. Access Monitoring Tools

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **Alertmanager**: http://localhost:9093

### 4. Import Grafana Dashboard

The dashboard is automatically provisioned. If manual import is needed:
1. Log into Grafana
2. Go to Dashboards → Import
3. Upload `grafana-dashboard.json`

## Alert Configuration

Alerts are defined in `alerts/` directory:

### API Alerts (`api_alerts.yml`)
- **HighErrorRate**: Error rate > 5% for 5 minutes
- **HighResponseTime**: 95th percentile > 2s for 5 minutes
- **APIDown**: API service down for 1 minute
- **HighQueueDepth**: Queue > 1000 jobs for 5 minutes
- **AIModelNotLoaded**: AI model not loaded for 10 minutes
- **HighTempStorageUsage**: Temp storage > 10GB for 5 minutes
- **FrequentRateLimiting**: Frequent rate limiting detected

### Job Alerts (`job_alerts.yml`)
- **HighJobFailureRate**: Failure rate > 10% for 5 minutes
- **LongJobProcessingTime**: 95th percentile > 60s for 5 minutes
- **TooManyActiveJobs**: > 100 active jobs for 5 minutes
- **SlowAIInference**: AI inference > 10s for 5 minutes
- **HighAIModelErrorRate**: High AI model error rate

### System Alerts (`system_alerts.yml`)
- **HighCPUUsage**: CPU > 80% for 5 minutes
- **HighMemoryUsage**: Memory > 90% for 5 minutes
- **HighDiskUsage**: Disk > 85% for 5 minutes
- **DatabaseConnectionPoolExhausted**: DB connections > 80%
- **RedisHighMemoryUsage**: Redis memory > 90%
- **LowCacheHitRate**: Cache hit rate < 50% for 10 minutes

## Custom Metrics Implementation

### Adding New Metrics

1. Define metric in `api/app/core/metrics.py`:
```python
new_metric = Counter(
    'metric_name',
    'Description',
    ['label1', 'label2']
)
```

2. Track metric in your code:
```python
from app.core.metrics import new_metric

# Increment counter
new_metric.labels(label1='value1', label2='value2').inc()
```

### Using Metric Decorators

```python
from app.core.metrics import track_job_metrics, track_ai_inference

@track_job_metrics("my_job_type")
async def process_job():
    # Job processing logic
    pass

@track_ai_inference("my_model", "inference_mode")
async def run_inference():
    # AI inference logic
    pass
```

## Production Deployment

### Using Kubernetes

1. Deploy Prometheus Operator:
```bash
kubectl apply -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/bundle.yaml
```

2. Create ServiceMonitor for the application:
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: icon-extractor
spec:
  selector:
    matchLabels:
      app: icon-extractor
  endpoints:
  - port: metrics
    interval: 30s
```

### Using Docker Swarm

Deploy monitoring stack as services:
```bash
docker stack deploy -c docker-compose.monitoring.yml monitoring
```

## Monitoring Endpoints

### Health Checks
- `/health`: Basic health check
- `/health/detailed`: Detailed health with metrics
- `/ready`: Readiness probe
- `/live`: Liveness probe

### Metrics
- `/metrics`: Prometheus metrics endpoint
- `/api/v1/monitoring/stats`: Real-time system stats

## Best Practices

1. **Label Cardinality**: Keep label values bounded to prevent metric explosion
2. **Metric Naming**: Follow Prometheus naming conventions
3. **Alert Fatigue**: Configure appropriate thresholds to avoid alert spam
4. **Dashboard Organization**: Group related metrics in panels
5. **Data Retention**: Configure appropriate retention policies

## Troubleshooting

### High Memory Usage
Check for:
- Metric cardinality explosion
- Long retention periods
- Too frequent scrape intervals

### Missing Metrics
Verify:
- Application is exposing metrics endpoint
- Prometheus can reach the application
- Correct scrape configuration

### Alert Not Firing
Check:
- Alert expression in Prometheus UI
- Alertmanager is running and connected
- Alert routing configuration