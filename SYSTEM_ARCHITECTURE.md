# System Architecture

## Overview
Icon Extractor Pro is a production-ready image processing system built with modern web technologies and AI-powered background removal.

## Current Architecture (v2.1.0)

### Backend Stack
- **API Framework**: FastAPI (async Python)
- **Task Queue**: Celery with Redis broker
- **Database**: PostgreSQL (with automatic migrations)
- **Storage**: Local filesystem (S3-compatible interface ready)
- **AI Models**: ONNX Runtime with pre-downloaded models

### Frontend Stack
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **State Management**: React hooks
- **API Communication**: Axios with polling (no WebSocket)
- **UI Components**: Custom components with Tailwind CSS

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Model Storage**: Docker volumes for AI models (~336MB)
- **Database Migrations**: Alembic with automatic execution

## Key Design Decisions

### 1. No WebSocket Implementation
- **Status**: WebSocket endpoints exist in frontend but NOT implemented in backend
- **Solution**: Using HTTP polling with optimized intervals
  - 1 second polling without WebSocket
  - 3 seconds polling as fallback
- **Why**: Simpler architecture, easier debugging, sufficient for current needs

### 2. AI Model Management
- **Problem**: 336MB models downloading on every build (5+ minutes)
- **Solution**: External Docker volume with one-time download
- **Benefits**: 
  - Build time: 5 minutes → 30 seconds
  - Models persist across rebuilds
  - Shared between containers

### 3. Database Architecture
- **Single consolidated migration**: All schema in one file
- **Automatic migrations**: Run on container startup
- **No versioning complexity**: Fresh installs and updates handled identically

### 4. Processing Pipeline
```
User Upload → API → Storage → Celery Task → AI Processing → Results
     ↓                              ↓
  Frontend ← Polling (1s) ← Status Updates
```

### 5. Stateless Design
- **Jobs tracked in PostgreSQL**: Full job history and status
- **Temporary files**: Cleaned up after processing
- **Results in storage**: Accessible via API endpoints

## Performance Characteristics

### Processing Times
- **Icon extraction**: 3-7 seconds per job
- **Portrait mode**: 5-7 seconds (human segmentation model)
- **Grid processing**: Scales linearly with grid size
- **Status updates**: 1-3 second delay (polling based)

### Resource Usage
- **API container**: ~500MB RAM
- **Worker container**: ~1GB RAM during processing
- **AI models**: 336MB disk (cached in volume)
- **Database**: Minimal, metadata only

## Scalability Considerations

### Current Limitations
1. **No WebSocket**: Real-time updates rely on polling
2. **Local storage**: Not suitable for multi-server deployment
3. **Single worker**: Process one job at a time

### Easy Scaling Options
1. **Multiple workers**: `docker-compose scale worker=4`
2. **S3 storage**: Change STORAGE_BACKEND environment variable
3. **Load balancing**: Add nginx/traefik in front

### Future Enhancements (Not Implemented)
1. **WebSocket support**: For true real-time updates
2. **Distributed storage**: S3/MinIO integration
3. **Job priorities**: Process urgent jobs first
4. **Result caching**: Avoid reprocessing identical images

## Development Workflow

### Fast Development Cycle
1. **Models pre-downloaded**: No wait during builds
2. **Hot reload**: Frontend and backend auto-reload
3. **Migration-free**: Schema changes auto-applied

### Testing
- **Unit tests**: For core extraction logic
- **Integration tests**: API endpoint testing
- **Manual testing**: Frontend UI verification

## Security Model

### Current Implementation
- **API keys**: Optional authentication
- **CORS**: Configured for local development
- **File validation**: Image type checking
- **Rate limiting**: Built-in but configurable

### Production Recommendations
1. Enable API key requirement
2. Use HTTPS everywhere
3. Implement request signing
4. Add file size limits

## Monitoring & Debugging

### Available Tools
- **API logs**: Structured logging with context
- **Worker logs**: Detailed processing information
- **Database queries**: SQL logging enabled
- **Frontend console**: Detailed polling/status logs

### Common Issues
1. **"Stuck" jobs**: Usually frontend polling delay
2. **Slow builds**: Use fast build system with model volume
3. **Memory issues**: Scale workers horizontally
4. **Database locks**: Check migration status

## Configuration

### Environment Variables
```bash
# Core Settings
STORAGE_BACKEND=local          # or 's3'
ENABLE_AI_MODELS=true         # AI features
VITE_DISABLE_WEBSOCKET=true   # No WebSocket

# Performance
CELERY_CONCURRENCY=4          # Worker threads
API_WORKERS=2                 # API processes

# Development
DEBUG=true                    # Detailed logging
HOT_RELOAD=true              # Auto-restart
```

## Deployment Checklist

- [ ] Run `./download-models-to-volume.sh` once
- [ ] Use `./build-fast.sh` for quick builds
- [ ] Set production environment variables
- [ ] Configure API authentication
- [ ] Test extraction end-to-end
- [ ] Monitor logs during first runs
- [ ] Document any custom configurations

---

**Note**: This architecture prioritizes simplicity, reliability, and fast development cycles over complex real-time features.