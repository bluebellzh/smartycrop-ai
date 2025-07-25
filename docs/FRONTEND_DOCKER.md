# Frontend Docker Configuration

## Overview

The IconExtractor frontend is a Next.js 15 application located in the `smartcrop-web` directory. It provides a modern, responsive UI for image processing with AI-powered features.

## Docker Configuration

### docker-compose.yml

```yaml
frontend:
  build:
    context: ./smartcrop-web
    dockerfile: Dockerfile
    target: development
  ports:
    - "3000:3000"
  environment:
    - NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
  volumes:
    - ./smartcrop-web:/app
    - /app/node_modules
  depends_on:
    - api
  restart: unless-stopped
```

### Important Configuration Notes

1. **Volume Mounts**: 
   - `./smartcrop-web:/app` - Mounts the source code for hot reloading
   - `/app/node_modules` - Prevents host node_modules from overriding container's
   - **DO NOT** include `/app/.next` as it prevents proper compilation

2. **Development Mode**:
   - Uses `target: development` for hot reloading
   - Runs `npm run dev` with `--hostname 0.0.0.0` for Docker network access

3. **Production Mode**:
   - Change target to `production` for optimized builds
   - Uses multi-stage builds for smaller image size

## Dockerfile

The frontend uses a multi-stage Dockerfile:

```dockerfile
# Development stage
FROM node:20-alpine AS development
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev"]

# Production stage
FROM node:20-alpine AS production
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/next.config.ts ./
EXPOSE 3000
CMD ["npm", "start"]
```

## Package Configuration

### package.json Scripts

```json
{
  "scripts": {
    "dev": "next dev --hostname 0.0.0.0",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  }
}
```

Key changes:
- Removed `--turbopack` flag for stability
- Added `--hostname 0.0.0.0` for Docker network binding

### next.config.ts

```typescript
const nextConfig: NextConfig = {
  typescript: {
    ignoreBuildErrors: true,  // For development only
  },
  eslint: {
    ignoreDuringBuilds: true, // For development only
  },
  images: {
    remotePatterns: [
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '8000',
        pathname: '/api/v1/**',
      },
    ],
  },
};
```

## Starting the Frontend

### Development Mode

```bash
# Start all services including frontend
docker-compose up -d

# Start only frontend
docker-compose up -d frontend

# View logs
docker-compose logs -f frontend
```

### Access Points

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Troubleshooting

### Common Issues and Solutions

#### 1. Port 3000 Already in Use

**Symptoms**: 
- 404 errors when accessing localhost:3000
- Old server responding instead of Docker container

**Solution**:
```bash
# Find process using port 3000
lsof -i :3000 | grep LISTEN

# Kill the process (replace PID with actual process ID)
kill <PID>

# Restart frontend
docker-compose restart frontend
```

#### 2. Next.js Not Compiling Pages

**Symptoms**:
- 404 errors on all routes
- No compilation messages in logs

**Solution**:
```bash
# Remove the problematic volume mount
# Ensure docker-compose.yml does NOT include:
# - /app/.next

# Restart container
docker-compose down frontend
docker-compose up -d frontend
```

#### 3. Missing UI Components

**Symptoms**:
- Compilation errors about missing components
- Build failures mentioning @/components/ui/*

**Solution**:
```bash
# Ensure all UI components exist
ls smartcrop-web/src/components/ui/

# Required components:
# - button.tsx
# - card.tsx
# - dialog.tsx
# - dropdown-menu.tsx
# - input.tsx
# - toast.tsx
# - badge.tsx
# - confirmation-dialog.tsx
```

#### 4. Authentication Context Errors

**Symptoms**:
- "useAuth must be used within an AuthProvider" errors
- Pages failing to render

**Solution**:
Ensure layout.tsx includes AuthProvider:
```typescript
import { AuthProvider } from "@/contexts/AuthContext";

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
```

#### 5. Hot Reload Not Working

**Symptoms**:
- Changes not reflected after saving files
- Need to restart container for updates

**Solution**:
```bash
# Check volume mounts
docker-compose config | grep -A10 frontend

# Ensure source is properly mounted
# Should see: - ./smartcrop-web:/app

# Check file sync
docker exec iconextractor-frontend-1 ls -la /app/src/app/
```

## Development Workflow

### Making Changes

1. Edit files in `smartcrop-web/src`
2. Changes auto-reload in browser
3. Check logs for compilation errors:
   ```bash
   docker-compose logs -f frontend
   ```

### Adding Dependencies

```bash
# Add to package.json first
cd smartcrop-web
npm install <package-name>

# Rebuild container
docker-compose build frontend
docker-compose up -d frontend
```

### Environment Variables

Frontend environment variables:
- `NEXT_PUBLIC_API_URL`: Backend API URL
- `NEXT_PUBLIC_SITE_URL`: Frontend URL

Set in:
- `.env.local` for local development
- Docker environment in docker-compose.yml
- Production secrets for deployment

## Production Deployment

### Build Optimization

```bash
# Build production image
docker build -t iconextractor-frontend:prod \
  --target production \
  ./smartcrop-web

# Run production container
docker run -d \
  -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.example.com \
  iconextractor-frontend:prod
```

### Performance Tips

1. **Use Production Build**:
   - Smaller bundle sizes
   - Optimized assets
   - Better caching

2. **Enable CDN**:
   - Serve static assets from CDN
   - Configure in next.config.ts

3. **Image Optimization**:
   - Use Next.js Image component
   - Configure remote patterns for API images

4. **Monitoring**:
   - Add error tracking (Sentry)
   - Performance monitoring
   - User analytics

## Maintenance

### Updating Dependencies

```bash
# Update package.json
cd smartcrop-web
npm update

# Rebuild container
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

### Clearing Cache

```bash
# Stop container
docker-compose stop frontend

# Remove Next.js cache
docker exec iconextractor-frontend-1 rm -rf /app/.next

# Restart
docker-compose start frontend
```

### Logs and Debugging

```bash
# View all logs
docker-compose logs frontend

# Follow logs
docker-compose logs -f frontend

# Debug Next.js
docker exec -it iconextractor-frontend-1 sh
cd /app
npm run dev -- --debug
```

## Security Considerations

1. **Environment Variables**:
   - Never commit sensitive values
   - Use Docker secrets in production
   - Validate all NEXT_PUBLIC_* vars

2. **API Communication**:
   - Use HTTPS in production
   - Implement CORS properly
   - Add rate limiting

3. **Dependencies**:
   - Regular security updates
   - Audit with `npm audit`
   - Use lock files

4. **Build Process**:
   - Multi-stage builds
   - Non-root user in production
   - Minimal base images