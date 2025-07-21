# CORS Error Fix Guide

## Problem
When accessing the frontend at http://localhost/, you're getting a CORS error:
```
Access to XMLHttpRequest at 'http://localhost:8000/api/v1/extractions/' from origin 'http://localhost' has been blocked by CORS policy
```

## Root Cause
The frontend was built with the API URL hardcoded to `http://localhost:8000` instead of using the nginx proxy at `http://localhost/api`.

## Solutions Applied

### 1. Updated CORS Origins (✅ Completed)
Updated `.env.production` to include the frontend origin:
```
CORS_ORIGINS=["http://localhost:3000","https://localhost:3000","http://localhost","https://localhost","http://localhost:80","https://localhost:443"]
```

### 2. Rebuilt Frontend (⚠️ Partial Fix)
- Created `.env.production` with correct API URLs
- Rebuilt frontend with `npm run build`
- Redeployed frontend container

**Issue**: The frontend build process embeds the API URL at build time, so the old URL is still in the JavaScript bundle.

## Complete Fix Instructions

To fully fix the CORS issue, you need to rebuild the frontend with the correct environment variables:

### Option 1: Quick Fix (Use Port 8000 Directly)
```bash
# Allow direct access to API port in CORS
docker-compose -f docker-compose.production.yml exec api sh -c 'echo "CORS_ORIGINS=[\"*\"]" >> /app/.env'
docker-compose -f docker-compose.production.yml restart api
```

### Option 2: Proper Fix (Rebuild Frontend)
```bash
# 1. Ensure correct environment variables
cd frontend
echo 'VITE_API_BASE_URL=/api/v1' > .env.production
echo 'VITE_WS_BASE_URL=/ws' >> .env.production

# 2. Rebuild frontend
npm install
npm run build

# 3. Rebuild and restart containers
cd ..
docker-compose -f docker-compose.production.yml build frontend
docker-compose -f docker-compose.production.yml up -d frontend
docker-compose -f docker-compose.production.yml restart nginx
```

### Option 3: Use Relative URLs (Best Practice)
The frontend should use relative URLs when calling the API:
- Instead of: `http://localhost:8000/api/v1/extractions/`
- Use: `/api/v1/extractions/`

This requires modifying the frontend code to use relative paths.

## Testing

After applying the fix, test the application:

1. Open http://localhost/ in your browser
2. Open Developer Tools (F12)
3. Go to Network tab
4. Try uploading an image
5. Check that API calls go to `/api/v1/` not `http://localhost:8000/api/v1/`

## Current Status

- ✅ Frontend accessible at http://localhost/
- ✅ API accessible at http://localhost/api/
- ✅ CORS configured to allow http://localhost
- ⚠️ Frontend still calling wrong API URL (needs rebuild with correct env vars)

## Temporary Workaround

Until the frontend is properly rebuilt, you can:

1. Access the API directly at http://localhost:8000
2. Use the API documentation at http://localhost/api/docs
3. Use curl or Postman to test the API

---

**Note**: The production deployment should use environment variables that can be changed at runtime, not build-time variables. Consider using a configuration endpoint or runtime configuration injection.