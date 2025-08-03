# Deployment Configuration Guide

This guide explains how to configure SmartyCrop for different environments.

## Environment Variables

### Local Development (with Docker)

In `.env`:
```bash
# API runs in Docker, frontend uses proxy
NEXT_PUBLIC_API_URL=
# Leave empty to use proxy mode

# Apple OAuth
APPLE_CLIENT_ID=com.smartycrop
APPLE_REDIRECT_URI=https://YOUR_NGROK_URL.ngrok-free.app/auth/apple/callback
```

### Production Deployment

In production `.env`:
```bash
# Direct API calls to your backend
NEXT_PUBLIC_API_URL=https://api.smartycrop.com

# Apple OAuth
APPLE_CLIENT_ID=com.smartycrop
APPLE_REDIRECT_URI=https://app.smartycrop.com/auth/apple/callback

# Update CORS origins
CORS_ORIGINS=["https://app.smartycrop.com","https://smartycrop.com","https://www.smartycrop.com"]
```

## How It Works

### API Client Behavior

The frontend API client (`src/lib/api.ts`) automatically handles different environments:

- **When `NEXT_PUBLIC_API_URL` is set**: Direct API calls to the specified URL
- **When `NEXT_PUBLIC_API_URL` is empty**: Uses Next.js API routes as proxy (`/api/*`)

### OAuth Flows

OAuth providers (Google, Facebook, Apple) need special handling:

1. **Google/Facebook**: Always need direct backend URL (not proxy) because they redirect users
2. **Apple Sign In**: 
   - Uses proxy for API calls when in proxy mode
   - Redirect URI must match Apple Developer Console configuration

### Proxy Routes

The proxy routes (`src/app/api/[...path]/route.ts`) are only used in development:
- They forward requests from `/api/*` to `http://api:8000/api/v1/*`
- In production, these routes are never called because `NEXT_PUBLIC_API_URL` is set

## Production Checklist

1. **Set `NEXT_PUBLIC_API_URL`** to your production API URL
2. **Update Apple Redirect URI** in both:
   - Your `.env` file
   - Apple Developer Console
3. **Update CORS origins** to include your production domains
4. **Remove ngrok URLs** from CORS origins
5. **Ensure API is accessible** at the configured URL

## Testing

To test production configuration locally:

1. Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `.env`
2. Restart containers
3. Verify direct API calls work (no proxy)

## Common Issues

### "Failed to fetch" errors
- Check CORS configuration includes your frontend domain
- Verify API URL is correct and accessible

### OAuth redirect failures
- Ensure redirect URIs match exactly in provider console
- Check `getBackendUrl()` returns correct URL

### Apple Sign In issues
- Service ID must match `APPLE_CLIENT_ID`
- Redirect URI must be HTTPS (use ngrok for local testing)