# Fixed Authentication Endpoints

## Issue
The frontend was trying to call `/auth/register` but the backend routes are under `/api/v1/auth/register`.

## Solution
Updated all API calls in the frontend to use the correct prefix `/api/v1/`:

### Files Updated:
1. **src/hooks/useAuth.tsx**
   - `/auth/login` → `/api/v1/auth/login`
   - `/auth/register` → `/api/v1/auth/register`
   - `/auth/refresh` → `/api/v1/auth/refresh`
   - `/auth/logout` → `/api/v1/auth/logout`
   - `/users/me` → `/api/v1/users/me`
   - OAuth URLs also updated

2. **src/components/UserDashboard.tsx**
   - `/users/me` → `/api/v1/users/me`
   - `/users/me/points` → `/api/v1/users/me/points`
   - `/users/me/payments` → `/api/v1/users/me/payments`
   - `/users/me/api-keys` → `/api/v1/users/me/api-keys`

3. **src/lib/api.ts**
   - `/auth/refresh` → `/api/v1/auth/refresh`

## Testing
The registration endpoint now works correctly:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "TestPassword123@"}'
```

Returns a successful response with access token, refresh token, and user data.

## Password Requirements
The backend enforces strong password requirements:
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character
- Minimum length (likely 8 characters)