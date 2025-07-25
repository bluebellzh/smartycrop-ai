# Frontend Migration: Vite/React → Next.js 15

## Overview

The Icon Extractor frontend has been migrated from Vite + React to Next.js 15 with React 19. The new frontend is located in the `smartcrop-web` directory and provides improved performance, better developer experience, and production-ready features.

## Technology Stack Changes

### Previous Stack (Deprecated)
- **Build Tool**: Vite
- **Framework**: React 18.2
- **Styling**: Tailwind CSS v3
- **Directory**: `/frontend` (removed)

### New Stack
- **Framework**: Next.js 15.4.3
- **React Version**: React 19.1.0
- **Styling**: Tailwind CSS v4
- **Directory**: `/smartcrop-web`
- **Features**:
  - App Router
  - Server Components
  - Turbopack (development)
  - Built-in optimizations

## Docker Configuration Updates

### 1. Dockerfile Created
A multi-stage Dockerfile has been created at `/smartcrop-web/Dockerfile` with:
- **Builder stage**: Compiles the Next.js application
- **Production stage**: Runs the optimized build
- **Development stage**: Runs the development server with hot reload

### 2. Docker Compose Updates
All docker-compose files have been updated:

```yaml
# Previous (removed)
frontend:
  build:
    context: ./frontend
    dockerfile: Dockerfile
  environment:
    - VITE_API_BASE_URL=http://localhost:8000/api/v1

# New
frontend:
  build:
    context: ./smartcrop-web
    dockerfile: Dockerfile
    target: development  # or production
  environment:
    - NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 3. Updated Files
- `docker-compose.yml` - Development environment
- `docker-compose.production.yml` - Production environment
- `docker-compose.lite.yml` - Lightweight deployment
- `nginx.production.conf` - Updated upstream to port 3000

## Environment Variables

### Previous Variables (Deprecated)
```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_DISABLE_WEBSOCKET=true
VITE_API_PROXY_TARGET=http://api:8000
```

### New Variables
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Key Features in New Frontend

1. **Authentication Context**: Full OAuth and JWT support
2. **Dashboard**: User profile, points balance, usage stats
3. **Image Processing**: All three modes (icon, portrait, object)
4. **Background Management**: Two-phase processing
5. **Responsive Design**: Mobile-first approach
6. **Performance**: Optimized with Next.js features

## Migration Steps for Developers

1. **Pull Latest Changes**
   ```bash
   git pull origin main
   ```

2. **Clean Docker Environment**
   ```bash
   docker-compose down -v
   ./build.sh --clean
   ```

3. **Build and Start**
   ```bash
   docker-compose up -d
   ```

4. **Access Application**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/api/docs

## Development Workflow

### Local Development
```bash
cd smartcrop-web
npm install
npm run dev
```

### Docker Development
```bash
docker-compose up frontend
# or
docker-compose logs -f frontend
```

### Production Build
```bash
cd smartcrop-web
npm run build
npm start
```

## Breaking Changes

1. **Directory Structure**: Frontend moved from `/frontend` to `/smartcrop-web`
2. **Environment Variables**: All `VITE_*` variables replaced with `NEXT_PUBLIC_*`
3. **Port**: Frontend remains on port 3000 in all environments
4. **Build Process**: Next.js build process replaces Vite

## Troubleshooting

### Issue: Frontend not loading
- Check logs: `docker-compose logs frontend`
- Ensure port 3000 is available
- Verify environment variables are set

### Issue: API connection errors
- Verify `NEXT_PUBLIC_API_URL` is set correctly
- Check CORS settings in API
- Ensure API is running: `docker-compose ps api`

### Issue: Build failures
- Clear Next.js cache: `rm -rf smartcrop-web/.next`
- Rebuild: `docker-compose build --no-cache frontend`

## Benefits of Migration

1. **Performance**: 
   - Server-side rendering capabilities
   - Automatic code splitting
   - Image optimization
   - Built-in performance optimizations

2. **Developer Experience**:
   - Fast refresh with Turbopack
   - Built-in TypeScript support
   - API routes (if needed)
   - Better error handling

3. **Production Ready**:
   - Optimized builds
   - Automatic static optimization
   - CDN-ready assets
   - SEO improvements

## Future Enhancements

1. **Static Generation**: Convert marketing pages to static
2. **API Routes**: Move some client-side API calls to server
3. **Edge Runtime**: Deploy to edge for better performance
4. **Incremental Static Regeneration**: For dynamic content

---

**Note**: The old `/frontend` directory has been completely removed. All new development should happen in `/smartcrop-web`.