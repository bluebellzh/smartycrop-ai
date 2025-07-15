# Icon Extractor System Architecture - Mermaid Diagrams

## 1. 系统整体架构图

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Application<br/>React + TypeScript]
        API_CLIENT[API Clients<br/>Python/JS SDKs]
        MOBILE[Mobile Apps]
    end
    
    subgraph "API Gateway"
        LB[Load Balancer<br/>Nginx]
        RATE[Rate Limiter]
        AUTH[Auth Middleware<br/>JWT + API Key]
    end
    
    subgraph "Application Layer"
        API[FastAPI Service<br/>Python 3.11+]
        WORKER[Celery Workers<br/>Image Processing]
        SCHEDULER[Celery Beat<br/>Scheduled Tasks]
        CLEANUP[Cleanup Tasks<br/>File Management]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL 15+<br/>Job Metadata)]
        REDIS[(Redis 7+<br/>Message Broker)]
        LOCAL[Local Storage<br/>High-Performance SSD]
    end
    
    subgraph "File Management"
        UPLOADS[/storage/uploads/<br/>30min retention]
        RESULTS[/storage/results/<br/>1day retention]
        TEMP[/storage/temp/<br/>immediate cleanup]
    end
    
    subgraph "Processing Modules"
        ICON[Icon Extraction<br/>Grid Detection]
        PORTRAIT[Portrait Segmentation<br/>Background Removal]
        OBJECT[Object Detection<br/>Segmentation]
        BACKGROUND[Background Replacement<br/>Color/Image]
    end
    
    WEB --> LB
    API_CLIENT --> LB
    MOBILE --> LB
    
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
    
    SCHEDULER --> CLEANUP
    CLEANUP --> UPLOADS
    CLEANUP --> RESULTS
    CLEANUP --> TEMP
    
    WORKER --> ICON
    WORKER --> PORTRAIT
    WORKER --> OBJECT
    WORKER --> BACKGROUND
    
    LOCAL --> UPLOADS
    LOCAL --> RESULTS
    LOCAL --> TEMP
```

## 2. 图像处理完整时序图

```mermaid
sequenceDiagram
    participant U as User/Client
    participant API as FastAPI Service
    participant AUTH as Auth Service
    participant REDIS as Redis Queue
    participant WORKER as Celery Worker
    participant AI as AI Processing Engine
    participant STORAGE as Local Storage
    participant DB as PostgreSQL
    participant WEBHOOK as Webhook Service
    
    Note over U,WEBHOOK: Image Processing Flow
    
    U->>API: POST /api/v1/process (image + params)
    API->>AUTH: Validate API Key/JWT
    AUTH-->>API: Authentication Result
    
    alt Authentication Success
        API->>STORAGE: Save uploaded image
        STORAGE-->>API: File path
        
        API->>DB: Create job record
        DB-->>API: Job ID
        
        API->>REDIS: Queue processing task
        REDIS-->>API: Task queued
        
        API-->>U: 202 Accepted {job_id, status: "queued"}
        
        Note over REDIS,WORKER: Async Processing
        
        REDIS->>WORKER: Assign task
        WORKER->>DB: Update status to "processing"
        WORKER->>STORAGE: Read uploaded image
        
        alt Icon Extraction Mode
            WORKER->>AI: Grid detection algorithm
            AI->>AI: Hough transform detection
            AI->>AI: Extract individual icons
            AI-->>WORKER: Icon boundaries
        else Portrait Mode
            WORKER->>AI: Portrait segmentation
            AI->>AI: ModNet/U²-Net processing
            AI-->>WORKER: Segmented portrait
        else Object Mode
            WORKER->>AI: Object detection
            AI->>AI: GrabCut algorithm
            AI-->>WORKER: Object mask
        else Background Mode
            WORKER->>AI: Background replacement
            AI->>AI: Color/image replacement
            AI-->>WORKER: New background
        end
        
        WORKER->>STORAGE: Save processed results
        STORAGE-->>WORKER: Result paths
        
        WORKER->>DB: Update job status to "completed"
        
        opt Webhook Configured
            WORKER->>WEBHOOK: Send completion notification
            WEBHOOK-->>WORKER: Notification sent
        end
        
        Note over U,API: Result Retrieval
        
        U->>API: GET /api/v1/process/{job_id}
        API->>DB: Query job status
        DB-->>API: Job details
        API-->>U: Job status and results
        
        U->>API: GET /api/v1/process/{job_id}/download/{format}
        API->>STORAGE: Retrieve processed files
        STORAGE-->>API: File data
        API-->>U: Download processed files
        
    else Authentication Failed
        API-->>U: 401 Unauthorized
    end
    
    Note over STORAGE,DB: Background Cleanup
    
    loop Every Hour (Configurable)
        WORKER->>STORAGE: Check file ages
        STORAGE-->>WORKER: File metadata
        WORKER->>STORAGE: Delete expired files
        WORKER->>DB: Clean job records
    end
```

## 3. 批处理作业流程图

```mermaid
graph TD
    START([Batch Request]) --> VALIDATE{Validate Request}
    VALIDATE -->|Invalid| ERROR[Return Error]
    VALIDATE -->|Valid| CREATE[Create Parent Job]
    
    CREATE --> SPLIT[Split into Individual Tasks]
    SPLIT --> QUEUE[Queue All Tasks]
    
    QUEUE --> PROCESS1[Process Task 1]
    QUEUE --> PROCESS2[Process Task 2]
    QUEUE --> PROCESS3[Process Task N]
    
    PROCESS1 --> CHECK1{Task Complete?}
    PROCESS2 --> CHECK2{Task Complete?}
    PROCESS3 --> CHECK3{Task Complete?}
    
    CHECK1 -->|Success| STORE1[Store Result]
    CHECK1 -->|Failed| RETRY1[Retry Task]
    CHECK2 -->|Success| STORE2[Store Result]
    CHECK2 -->|Failed| RETRY2[Retry Task]
    CHECK3 -->|Success| STORE3[Store Result]
    CHECK3 -->|Failed| RETRY3[Retry Task]
    
    RETRY1 --> PROCESS1
    RETRY2 --> PROCESS2
    RETRY3 --> PROCESS3
    
    STORE1 --> AGGREGATE{All Tasks Complete?}
    STORE2 --> AGGREGATE
    STORE3 --> AGGREGATE
    
    AGGREGATE -->|No| WAIT[Wait for Others]
    WAIT --> AGGREGATE
    
    AGGREGATE -->|Yes| COMBINE[Combine Results]
    COMBINE --> PACKAGE[Package as ZIP]
    PACKAGE --> NOTIFY[Send Notification]
    NOTIFY --> END([Batch Complete])
```

## 4. 文件生命周期管理流程图

```mermaid
graph TB
    subgraph "File Upload"
        UPLOAD[File Upload] --> VALIDATE_FILE{Validate File}
        VALIDATE_FILE -->|Valid| SAVE_UPLOAD[Save to /uploads/]
        VALIDATE_FILE -->|Invalid| REJECT[Reject Upload]
        SAVE_UPLOAD --> CONVERT[Convert to PNG if needed]
        CONVERT --> QUEUE_PROCESS[Queue Processing]
    end
    
    subgraph "Processing Phase"
        QUEUE_PROCESS --> PROCESS[Process Image]
        PROCESS --> TEMP[Create Temp Files]
        TEMP --> AI_PROCESS[AI Processing]
        AI_PROCESS --> SAVE_RESULT[Save to /results/]
        AI_PROCESS --> CLEANUP_TEMP[Delete Temp Files]
    end
    
    subgraph "File Retention"
        SAVE_RESULT --> TIMER1[30min Timer - Uploads]
        SAVE_RESULT --> TIMER2[1day Timer - Results]
        
        TIMER1 --> CLEANUP1[Delete Upload Files]
        TIMER2 --> CLEANUP2[Delete Result Files]
    end
    
    subgraph "Cleanup System"
        SCHEDULER[Celery Beat Scheduler] --> CLEANUP_TASK[Cleanup Task]
        CLEANUP_TASK --> CHECK_DISK{Check Disk Usage}
        
        CHECK_DISK -->|Normal < 80%| NORMAL_CLEANUP[Normal Cleanup]
        CHECK_DISK -->|High 80-90%| AGGRESSIVE_CLEANUP[Aggressive Cleanup]
        CHECK_DISK -->|Critical > 90%| EMERGENCY_CLEANUP[Emergency Cleanup]
        
        NORMAL_CLEANUP --> APPLY_RETENTION[Apply Retention Policies]
        AGGRESSIVE_CLEANUP --> REDUCE_RETENTION[Reduce Retention Times]
        EMERGENCY_CLEANUP --> IMMEDIATE_CLEANUP[Immediate Cleanup]
        
        APPLY_RETENTION --> MONITOR[Monitor & Log]
        REDUCE_RETENTION --> MONITOR
        IMMEDIATE_CLEANUP --> MONITOR
    end
    
    subgraph "Configuration"
        CONFIG[Environment Variables] --> RETENTION_CONFIG[Retention Settings]
        RETENTION_CONFIG --> UPLOAD_30MIN[Uploads: 30min]
        RETENTION_CONFIG --> RESULT_1DAY[Results: 1day]
        RETENTION_CONFIG --> TEMP_IMMEDIATE[Temp: Immediate]
        RETENTION_CONFIG --> CLEANUP_1HOUR[Cleanup: 1hour]
    end
```

## 5. 实时WebSocket通信时序图

```mermaid
sequenceDiagram
    participant CLIENT as Web Client
    participant WS as WebSocket Handler
    participant API as FastAPI Service
    participant REDIS as Redis Pub/Sub
    participant WORKER as Celery Worker
    
    Note over CLIENT,WORKER: WebSocket Connection Setup
    
    CLIENT->>WS: Connect WebSocket
    WS->>CLIENT: Connection established
    
    CLIENT->>WS: Subscribe to job updates
    WS->>REDIS: Subscribe to job channel
    
    Note over CLIENT,WORKER: Job Processing Updates
    
    CLIENT->>API: Start processing job
    API->>REDIS: Queue job
    API->>REDIS: Publish job started
    
    REDIS->>WS: Job started event
    WS->>CLIENT: Send job status update
    
    REDIS->>WORKER: Process job
    WORKER->>REDIS: Publish progress update (25%)
    
    REDIS->>WS: Progress event
    WS->>CLIENT: Send progress update
    
    WORKER->>REDIS: Publish progress update (50%)
    REDIS->>WS: Progress event
    WS->>CLIENT: Send progress update
    
    WORKER->>REDIS: Publish progress update (75%)
    REDIS->>WS: Progress event
    WS->>CLIENT: Send progress update
    
    WORKER->>REDIS: Publish job completed
    REDIS->>WS: Job completed event
    WS->>CLIENT: Send completion notification
    
    Note over CLIENT,WORKER: Error Handling
    
    alt Processing Error
        WORKER->>REDIS: Publish error event
        REDIS->>WS: Error event
        WS->>CLIENT: Send error notification
    end
    
    Note over CLIENT,WS: Connection Cleanup
    
    CLIENT->>WS: Disconnect
    WS->>REDIS: Unsubscribe from channels
    WS->>CLIENT: Connection closed
```

## 6. 认证授权流程图

```mermaid
graph TB
    START([API Request]) --> CHECK_AUTH{Has Auth Header?}
    
    CHECK_AUTH -->|No| UNAUTH[401 Unauthorized]
    CHECK_AUTH -->|Yes| EXTRACT[Extract Token/API Key]
    
    EXTRACT --> TYPE{Token Type?}
    
    TYPE -->|API Key| VALIDATE_KEY[Validate API Key]
    TYPE -->|JWT| VALIDATE_JWT[Validate JWT Token]
    
    VALIDATE_KEY --> DB_CHECK[Check Database]
    DB_CHECK --> KEY_VALID{Key Valid?}
    
    KEY_VALID -->|Yes| CHECK_LIMITS[Check Rate Limits]
    KEY_VALID -->|No| UNAUTH
    
    VALIDATE_JWT --> JWT_VERIFY[Verify Signature]
    JWT_VERIFY --> JWT_VALID{JWT Valid?}
    
    JWT_VALID -->|Yes| CHECK_EXPIRY[Check Expiry]
    JWT_VALID -->|No| UNAUTH
    
    CHECK_EXPIRY -->|Valid| CHECK_LIMITS
    CHECK_EXPIRY -->|Expired| UNAUTH
    
    CHECK_LIMITS --> RATE_OK{Rate Limit OK?}
    
    RATE_OK -->|Yes| CHECK_PERMS[Check Permissions]
    RATE_OK -->|No| RATE_LIMIT[429 Rate Limited]
    
    CHECK_PERMS --> PERMS_OK{Has Permission?}
    
    PERMS_OK -->|Yes| ALLOW[Allow Request]
    PERMS_OK -->|No| FORBIDDEN[403 Forbidden]
    
    ALLOW --> LOG[Log Access]
    LOG --> CONTINUE[Continue to Handler]
```

## 7. 系统监控告警流程图

```mermaid
graph TB
    subgraph "Metrics Collection"
        METRICS[System Metrics] --> CPU[CPU Usage]
        METRICS --> MEMORY[Memory Usage]
        METRICS --> DISK[Disk Usage]
        METRICS --> QUEUE[Queue Length]
        METRICS --> RESPONSE[Response Times]
        METRICS --> ERROR[Error Rates]
    end
    
    subgraph "Health Checks"
        HEALTH[Health Check] --> API_HEALTH[API Health]
        HEALTH --> DB_HEALTH[Database Health]
        HEALTH --> REDIS_HEALTH[Redis Health]
        HEALTH --> WORKER_HEALTH[Worker Health]
    end
    
    subgraph "Alerting Rules"
        CPU --> CPU_ALERT{CPU > 80%}
        MEMORY --> MEM_ALERT{Memory > 85%}
        DISK --> DISK_ALERT{Disk > 90%}
        QUEUE --> QUEUE_ALERT{Queue > 1000}
        RESPONSE --> RESP_ALERT{Response > 5s}
        ERROR --> ERROR_ALERT{Error Rate > 5%}
    end
    
    subgraph "Alert Actions"
        CPU_ALERT -->|Yes| SCALE_UP[Scale Up Pods]
        MEM_ALERT -->|Yes| RESTART[Restart Service]
        DISK_ALERT -->|Yes| EMERGENCY_CLEANUP[Emergency Cleanup]
        QUEUE_ALERT -->|Yes| ADD_WORKERS[Add Workers]
        RESP_ALERT -->|Yes| INVESTIGATE[Investigate Performance]
        ERROR_ALERT -->|Yes| CHECK_LOGS[Check Error Logs]
    end
    
    subgraph "Notifications"
        SCALE_UP --> SLACK[Slack Notification]
        RESTART --> EMAIL[Email Alert]
        EMERGENCY_CLEANUP --> SMS[SMS Alert]
        ADD_WORKERS --> SLACK
        INVESTIGATE --> EMAIL
        CHECK_LOGS --> SLACK
    end
    
    subgraph "Recovery Actions"
        EMERGENCY_CLEANUP --> CLEANUP_FILES[Clean Old Files]
        CLEANUP_FILES --> MONITOR_DISK[Monitor Disk Space]
        MONITOR_DISK --> DISK_OK{Disk Usage OK?}
        DISK_OK -->|No| CLEANUP_FILES
        DISK_OK -->|Yes| NORMAL_OPS[Resume Normal Operations]
    end
```

## 8. 部署架构图

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx Load Balancer<br/>SSL Termination]
    end
    
    subgraph "API Tier"
        API1[FastAPI Instance 1<br/>500m CPU, 1Gi RAM]
        API2[FastAPI Instance 2<br/>500m CPU, 1Gi RAM]
        API3[FastAPI Instance 3<br/>500m CPU, 1Gi RAM]
    end
    
    subgraph "Worker Tier"
        WORKER1[Celery Worker 1<br/>1000m CPU, 2Gi RAM]
        WORKER2[Celery Worker 2<br/>1000m CPU, 2Gi RAM]
        WORKER3[Celery Worker 3<br/>1000m CPU, 2Gi RAM]
        WORKER4[Celery Worker 4<br/>1000m CPU, 2Gi RAM]
        WORKER5[Celery Worker 5<br/>1000m CPU, 2Gi RAM]
    end
    
    subgraph "Scheduler"
        SCHEDULER[Celery Beat<br/>Scheduled Tasks]
    end
    
    subgraph "Data Layer"
        POSTGRES[PostgreSQL 15<br/>Primary + Read Replicas]
        REDIS[Redis 7<br/>2GB Memory, LRU Policy]
    end
    
    subgraph "Storage"
        STORAGE[Local SSD Storage<br/>High Performance]
        BACKUP[Backup Storage<br/>Automated Backups]
    end
    
    subgraph "Monitoring"
        PROMETHEUS[Prometheus<br/>Metrics Collection]
        GRAFANA[Grafana<br/>Dashboards]
        ALERTS[AlertManager<br/>Notifications]
    end
    
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> POSTGRES
    API2 --> POSTGRES
    API3 --> POSTGRES
    
    API1 --> REDIS
    API2 --> REDIS
    API3 --> REDIS
    
    REDIS --> WORKER1
    REDIS --> WORKER2
    REDIS --> WORKER3
    REDIS --> WORKER4
    REDIS --> WORKER5
    
    SCHEDULER --> REDIS
    
    WORKER1 --> STORAGE
    WORKER2 --> STORAGE
    WORKER3 --> STORAGE
    WORKER4 --> STORAGE
    WORKER5 --> STORAGE
    
    STORAGE --> BACKUP
    
    API1 --> PROMETHEUS
    API2 --> PROMETHEUS
    API3 --> PROMETHEUS
    WORKER1 --> PROMETHEUS
    WORKER2 --> PROMETHEUS
    WORKER3 --> PROMETHEUS
    WORKER4 --> PROMETHEUS
    WORKER5 --> PROMETHEUS
    
    PROMETHEUS --> GRAFANA
    PROMETHEUS --> ALERTS
```

这些Mermaid图表展示了Icon Extractor系统的完整架构，包括：

1. **系统整体架构** - 展示所有组件和它们之间的关系
2. **图像处理时序图** - 详细的处理流程，包括认证、处理、存储和清理
3. **批处理流程** - 批量作业的处理逻辑
4. **文件生命周期管理** - 文件的上传、处理、存储和清理流程
5. **实时WebSocket通信** - 实时状态更新机制
6. **认证授权流程** - 安全验证流程
7. **系统监控告警** - 监控和告警机制
8. **部署架构** - 生产环境的部署结构

这些图表涵盖了系统的核心功能和运维需求，为开发和部署提供了清晰的指导。