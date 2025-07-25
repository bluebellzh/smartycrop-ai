# Cleanup System Workflow Diagram

## 完整清理流程图

```mermaid
graph TD
    A[Celery Beat Scheduler<br/>每日3:00 AM] --> B[cleanup_with_analytics Task]
    
    B --> C{Dry Run Mode?}
    C -->|Yes| D[收集统计信息<br/>不删除数据]
    C -->|No| E[开始完整清理流程]
    
    E --> F[步骤1: 收集清理统计信息<br/>_get_cleanup_statistics]
    F --> G[步骤2: 聚合分析数据<br/>_aggregate_analytics_data]
    G --> H[步骤3: 执行数据库清理<br/>_execute_cleanup]
    H --> I[步骤4: 删除存储文件<br/>_cleanup_storage_files]
    
    D --> J[返回统计结果]
    I --> K[返回完整结果]
    
    %% 详细流程展开
    F --> F1[查询即将删除的作业统计]
    F1 --> F2[按状态分组计数]
    F2 --> F3[计算存储大小]
    F3 --> F4[统计用户和API密钥]
    
    G --> G1[调用aggregate_extraction_jobs函数]
    G1 --> G2[从extraction_jobs提取数据]
    G2 --> G3[按日期+小时+用户分组]
    G3 --> G4[插入extraction_analytics表]
    
    H --> H1[调用cleanup_old_extraction_jobs_with_files]
    H1 --> H2[收集文件键列表]
    H2 --> H3[删除webhook_deliveries]
    H3 --> H4[删除extraction_jobs记录]
    H4 --> H5[返回删除统计+文件列表]
    
    I --> I1[遍历文件键列表]
    I1 --> I2{存储后端类型}
    I2 -->|S3| I3[调用S3 delete_object]
    I2 -->|Local| I4[删除本地文件]
    I3 --> I5[记录删除成功/失败]
    I4 --> I5
    
    %% 样式
    classDef process fill:#e1f5fe
    classDef storage fill:#f3e5f5
    classDef decision fill:#fff3e0
    classDef success fill:#e8f5e8
    classDef error fill:#ffebee
    
    class A,B,E,F,G,H,I process
    class F1,F2,F3,F4,G1,G2,G3,G4,H1,H2,H3,H4,H5,I1,I3,I4,I5 storage
    class C,I2 decision
    class J,K success
```

## 数据库表影响详图

```mermaid
erDiagram
    extraction_jobs ||--o{ webhook_deliveries : "job_id"
    extraction_jobs ||--o{ extraction_analytics : "aggregated_from"
    users ||--o{ extraction_jobs : "user_id"
    api_keys ||--o{ extraction_jobs : "api_key_id"
    
    extraction_jobs {
        uuid id PK "主键"
        uuid user_id FK "用户ID"
        uuid api_key_id FK "API密钥ID"
        extraction_mode mode "提取模式"
        job_status status "作业状态"
        timestamp created_at "创建时间 - 清理依据"
        varchar image_key "上传文件键 - 需删除"
        jsonb result_data "结果数据 - 包含文件路径"
        jsonb intermediate_result "中间结果 - 背景移除文件"
        varchar original_file_key "原始文件键"
        varchar processed_file_key "处理后文件键"
    }
    
    extraction_analytics {
        uuid id PK "主键"
        date date "聚合日期"
        integer hour "小时(0-23)"
        uuid user_id "用户ID"
        uuid api_key_id "API键ID"
        integer total_jobs "总作业数"
        integer successful_jobs "成功作业数"
        integer failed_jobs "失败作业数"
        bigint total_processing_time_ms "总处理时间"
        integer total_icons_extracted "提取图标总数"
        integer total_points_used "使用积分总数"
        timestamp created_at "创建时间"
        timestamp updated_at "更新时间"
    }
    
    webhook_deliveries {
        uuid id PK "主键"
        uuid job_id FK "关联作业ID - 级联删除"
        varchar event_type "事件类型"
        jsonb payload "载荷数据"
        webhook_status status "投递状态"
        timestamp created_at "创建时间"
    }
```

## 文件收集策略详图

```mermaid
graph LR
    A[cleanup_old_extraction_jobs_with_files] --> B[文件收集CTE查询]
    
    B --> C1[image_key<br/>上传文件]
    B --> C2[original_file_key<br/>原始文件]
    B --> C3[processed_file_key<br/>处理文件]
    B --> C4[result_data->'storage'->'icons'<br/>提取的图标文件]
    B --> C5[result_data->>'showcase'<br/>展示图片]
    B --> C6[result_data->>'metadata'<br/>元数据文件]
    B --> C7[intermediate_result->>'storage_key'<br/>背景移除中间文件]
    
    C1 --> D[UNION ALL合并所有文件键]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    C7 --> D
    
    D --> E[ARRAY_AGG去重收集]
    E --> F[返回文件键数组]
    
    %% 示例数据
    G[示例文件路径]
    G --> G1["uploads/user123/photo.jpg"]
    G --> G2["results/job456/icon1.png"]
    G --> G3["results/job456/icon2.png"]
    G --> G4["results/job456/showcase.jpg"]
    G --> G5["intermediate/bg_removed_789.png"]
    
    classDef fileType fill:#e3f2fd
    classDef example fill:#f1f8e9
    
    class C1,C2,C3,C4,C5,C6,C7 fileType
    class G1,G2,G3,G4,G5 example
```

## 时间序列流程图

```mermaid
gantt
    title 清理系统执行时间线
    dateFormat HH:mm:ss
    axisFormat %H:%M:%S
    
    section 每日清理任务
    Celery Beat触发    :milestone, m1, 03:00:00, 0m
    
    section 数据收集阶段
    收集清理统计信息     :stats, 03:00:01, 10s
    查询作业状态分布     :after stats, 5s
    计算存储使用量      :5s
    统计用户API使用     :5s
    
    section 分析数据聚合
    调用聚合函数       :agg, after stats, 15s
    按时间分组数据      :after agg, 10s
    插入analytics表    :5s
    
    section 数据库清理
    收集文件键        :collect, after agg, 20s
    删除webhook记录    :after collect, 5s
    删除extraction_jobs :10s
    返回删除统计       :5s
    
    section 存储文件清理
    遍历文件列表       :files, after collect, 30s
    S3/本地文件删除     :after files, 25s
    记录删除结果       :5s
    
    section 完成
    返回最终结果       :milestone, m2, after files, 0m
    更新监控指标       :after files, 10s
```

## 错误处理流程

```mermaid
flowchart TD
    A[开始清理任务] --> B{数据库连接正常?}
    B -->|否| E1[记录连接错误<br/>任务失败退出]
    B -->|是| C[收集统计信息]
    
    C --> D{统计查询成功?}
    D -->|否| E2[记录SQL错误<br/>继续执行清理]
    D -->|是| F[数据聚合]
    
    F --> G{聚合函数成功?}
    G -->|否| E3[记录聚合错误<br/>继续数据库清理]
    G -->|是| H[数据库清理]
    
    H --> I{清理函数成功?}
    I -->|否| E4[记录清理错误<br/>任务失败退出]
    I -->|是| J[文件删除]
    
    J --> K{文件删除过程}
    K --> L[单个文件删除]
    L --> M{删除成功?}
    M -->|否| N[记录失败文件<br/>继续下一个]
    M -->|是| O[记录成功删除]
    
    N --> P{还有文件?}
    O --> P
    P -->|是| L
    P -->|否| Q[返回最终结果]
    
    E2 --> F
    E3 --> H
    
    classDef error fill:#ffcdd2
    classDef process fill:#c8e6c9
    classDef decision fill:#fff9c4
    
    class E1,E2,E3,E4,N error
    class A,C,F,H,J,L,O,Q process
    class B,D,G,I,K,M,P decision
```

## 性能影响分析

### 清理前后数据量对比

```
📊 数据库表大小变化 (7天保留期)

extraction_jobs:
├── 清理前: ~10M records (2.5GB)
├── 清理后: ~500K records (125MB)
└── 减少: 95% ↓

extraction_analytics:
├── 增加: ~168 records/week (持续积累)
├── 存储: 长期历史数据
└── 大小: <1MB/年

webhook_deliveries:
├── 级联删除: 跟随作业记录
└── 减少: 95% ↓

存储文件:
├── S3/Local: 删除关联文件
├── 类型: uploads/, results/, intermediate/
└── 节省: 对应磁盘空间
```

### 执行时间分析

```
⏱️ 清理任务执行时间 (估算)

小型部署 (~1K jobs/day):
├── 数据收集: 1-2秒
├── 数据聚合: 2-3秒  
├── 数据库清理: 3-5秒
├── 文件删除: 5-10秒
└── 总计: ~15秒

中型部署 (~10K jobs/day):
├── 数据收集: 5-10秒
├── 数据聚合: 10-15秒
├── 数据库清理: 15-30秒
├── 文件删除: 30-60秒
└── 总计: ~2分钟

大型部署 (~100K jobs/day):
├── 数据收集: 30-60秒
├── 数据聚合: 1-2分钟
├── 数据库清理: 2-5分钟
├── 文件删除: 5-10分钟
└── 总计: ~15分钟
```