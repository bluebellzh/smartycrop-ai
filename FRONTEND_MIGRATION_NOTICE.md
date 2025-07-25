# Frontend Migration Notice

## Deprecation of Old Frontend

The original frontend located in `/frontend` directory has been **DEPRECATED** and replaced with the new Next.js-based frontend in `/smartcrop-web`.

### What Changed:

1. **Technology Stack**: 
   - Old: Vite + React
   - New: Next.js 15 + React 19

2. **Docker Configuration**:
   - All `docker-compose*.yml` files now use `./smartcrop-web` as the frontend context
   - Frontend service now runs on port 3000 in all environments
   - Updated nginx configuration to proxy to port 3000

3. **Environment Variables**:
   - Old: `VITE_API_BASE_URL`
   - New: `NEXT_PUBLIC_API_URL`

### Migration Summary:

- ✅ Created Dockerfile for smartcrop-web
- ✅ Updated docker-compose.yml
- ✅ Updated docker-compose.production.yml
- ✅ Updated docker-compose.lite.yml
- ✅ Updated nginx.production.conf
- ✅ Updated build.sh script
- ✅ Added .dockerignore for optimized builds

### Running the New Frontend:

```bash
# Development
docker-compose up frontend

# Production
docker-compose -f docker-compose.production.yml up frontend

# Lite version
docker-compose -f docker-compose.lite.yml up frontend
```

### Old Frontend Removal:

The `/frontend` directory and all its dependencies have been removed from the project. All Docker configurations now point to `/smartcrop-web`.

### Next Steps:

1. Ensure all team members pull the latest changes
2. Rebuild Docker images: `./build.sh --clean`
3. Update any CI/CD pipelines to use the new frontend path
4. Update any deployment scripts or documentation

---

**Note**: The old frontend directory has been completely removed. Do not attempt to use it.